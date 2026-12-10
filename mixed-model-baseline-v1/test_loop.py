"""Coder <-> Test Engineer loop: decisions, lineage and test split, with simulated models and tests.

Uses the real saved baseline study and PM injection package (read only). No
model, Ollama or Docker call is made.
"""
import asyncio
import copy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

import run_baseline as base
import run_loop
import run_pm_replay as replay
from check_suites import load_items, load_suite
from tester_diagnosis import DIAGNOSE_GUIDANCE

TASK = 0
ITEMS = load_items()
ITEM = ITEMS[TASK]
SUITE = load_suite(TASK)
_, ENTRIES = replay.load_interventions(run_loop.DEFAULT_INJECTIONS)
ENTRY = ENTRIES[ITEM['task_id']]
SRC = replay.source_folder(run_loop.DEFAULT_BASELINE, ENTRY)
CODER_SYSTEM = replay.read_json(SRC / 'coder_input.json')['system_messages']
CLEAN_PM = (SRC / 'project_manager.txt').read_text(encoding='utf-8')
REPORT = json.dumps(dict(verdict='faults_found', faults=[dict(
    failing_tests=[SUITE['cases'][0]['name']], symptom='wrong result', cause='bug', location='return')]))
PASS_REPORT = json.dumps(dict(verdict='no_faults_found', faults=[],
    summary='All tests passed; no further action is needed.'))
GOOD, BAD = 'def has_close_elements(numbers, threshold):\n    return "good"\n', \
            'def has_close_elements(numbers, threshold):\n    return "bad"\n'


class FakeConfig:
    def __init__(self, llm):
        self.llm = SimpleNamespace(**llm)

    def model_copy(self, deep=False):
        return copy.deepcopy(self)


class FakeProvider:
    requests = []
    coder = None   # function(payload) -> code text

    def __init__(self, config):
        self.config = config.llm
        self.prompt = self.completion = 0

    def get_costs(self):
        return SimpleNamespace(total_prompt_tokens=self.prompt, total_completion_tokens=self.completion)

    async def aask(self, prompt, system_msgs=None):
        payload = json.loads(prompt)
        self.requests.append((prompt, payload, system_msgs))
        self.prompt += 11
        self.completion += 7
        if 'test_results' in payload and 'previous_code' not in payload:
            return REPORT if json.loads(payload['test_results'])['summary']['failed'] else PASS_REPORT
        return FakeProvider.coder(payload)


class FakeAction:
    def __init__(self, guidance, config):
        self.guidance, self.llm, self.prefix = guidance, FakeProvider(config), ''


class FakeRole:
    def __init__(self, name, profile, goal, actions, config):
        self.name, self.actions, self.llm = name, actions, actions[0].llm
        actions[0].prefix = CODER_SYSTEM[0] if name == 'coder' else f'You are {name}.'

    async def run(self, prompt):
        action = self.actions[0]
        return SimpleNamespace(content=await action.llm.aask(prompt, system_msgs=[action.prefix, action.guidance]))


LOOP_RUNTIME = run_loop.loop_runtime


def fake_runtime():
    specs = [(r, r, CODER_SYSTEM[1] if r == 'coder' else f'Guidance for {r}') for r in base.ROLES]
    return LOOP_RUNTIME(dict(Config=FakeConfig, Action=FakeAction, Role=FakeRole, specs=specs,
        unwrap=lambda text: text, recording=dict(llm_classes=[FakeProvider], role_classes=[FakeRole])))


def fake_tests(code, fail_first_case_only=True):
    """Docker stand-in: 'good' code passes everything; otherwise the first hand-written case and official fail."""
    good = '"good"' in code
    checks = [dict(name=c['name'], kind='additional', expected_literal=c['expected_literal'],
                   status='passed' if good or (fail_first_case_only and i) else 'failed',
                   actual_repr='True' if good else "'bad'") for i, c in enumerate(SUITE['cases'])]
    checks.append(dict(name='official_humaneval', kind='official', status='passed' if good else 'failed',
                       error=None if good else 'AssertionError: SECRET_OFFICIAL_DETAIL'))
    return dict(checks=checks, official_status=checks[-1]['status'])


class LoopTests(unittest.TestCase):
    def setUp(self):
        FakeProvider.requests = []
        self.directory = tempfile.TemporaryDirectory()
        self.out = Path(self.directory.name)

    def tearDown(self):
        self.directory.cleanup()

    def run_loop(self, condition, recovery='lineage', max_rounds=3, max_restores=1):
        rt = fake_runtime()
        configs = base.load_configs(base.ROOT / 'config/config2.yaml', rt)
        run = run_loop.LoopRun(configs, ITEM, ENTRY, run_loop.DEFAULT_BASELINE, run_loop.DEFAULT_INJECTIONS,
                               self.out, rt, SUITE, fake_tests, condition, recovery, max_rounds, max_restores)
        with asyncio.Runner() as loop:
            summary = loop.run(run.run())
        evaluation = run_loop.grade(run, summary, self.out)
        graph = json.loads((self.out / 'lineage.json').read_text())
        return run, summary, evaluation, {n['id']: n for n in graph['nodes']}

    def decisions(self, run):
        return [e['decision'] for e in run.events]

    def edge(self, nodes, target, source):
        return next(e for e in nodes[target]['inputs'] if e['node'] == source)

    def assert_official_hidden(self):
        for prompt, _, _ in FakeProvider.requests:
            self.assertNotIn('SECRET_OFFICIAL_DETAIL', prompt)
            self.assertNotIn('official_humaneval', prompt)
            self.assertNotIn(ITEM['test'].strip()[:60], prompt)

    def test_case_b_coder_mistake_loops_back_to_coder(self):
        FakeProvider.coder = lambda p: GOOD if 'previous_code' in p else BAD
        run, summary, evaluation, nodes = self.run_loop('clean')
        self.assertEqual(self.decisions(run), ['loop', 'stop_passed'])
        self.assertEqual(run.events[0]['case'], 'B')
        self.assertEqual(summary['outcome'], 'passed_after_loop')
        self.assertEqual((summary['coder_calls'], summary['tester_calls'], summary['restores']), (2, 2, 0))
        # The Tester reports on passing code too: no faults, no further action.
        passed = run.events[-1]
        self.assertEqual((passed['tester_node'], passed['tester_verdict']), ('test_engineer#2', 'no_faults_found'))
        self.assertTrue(passed['tester_verdict_matches_tests'])
        report = json.loads((self.out / 'calls/test_engineer-2.json').read_text())
        self.assertEqual(report['checks']['summary'], 'All tests passed; no further action is needed.')
        data_inputs = {e['node'] for e in nodes['test_engineer#2']['inputs'] if nodes[e['node']]['kind'] != 'configuration'}
        self.assertEqual(data_inputs, {'specification', 'coder#2', 'tests#2'})
        self.assertEqual((run.events[0]['tester_verdict'], run.events[0]['tester_verdict_matches_tests']),
                         ('faults_found', True))
        self.assertEqual(evaluation['first_coder']['official_status'], 'failed')
        self.assertEqual(evaluation['final']['official_status'], 'passed')
        # coder#2 depends on the exact nodes of the previous round, all verified.
        sources = {e['node']: e['status'] for e in nodes['coder#2']['inputs'] if e.get('via')}
        for source in ['project_manager#1', 'coder#1', 'test_engineer#1', 'tests#1', 'specification']:
            self.assertEqual(sources[source], 'verified', source)
        self.assertEqual(self.edge(nodes, 'tests#1', 'coder#1')['status'], 'verified')
        self.assertEqual(nodes['tests#1']['kind'], 'test_execution')
        self.assertEqual(run_loop.upstream_mismatches(run.graph, 'coder#2'), [])
        # The Coder keeps the recorded system instructions in every round.
        coder_systems = [s for _, p, s in FakeProvider.requests if 'previous_stage' in p and p['previous_stage'] == 'project_manager']
        self.assertTrue(coder_systems and all(s == CODER_SYSTEM for s in coder_systems))
        tester = next(p for _, p, s in FakeProvider.requests if s[1] == DIAGNOSE_GUIDANCE)
        self.assertNotIn('official_humaneval', json.loads(tester['test_results']))
        self.assert_official_hidden()
        self.assertTrue((self.out / 'tests/tests-1.json').is_file())
        self.assertEqual((self.out / 'final.py').read_text(), GOOD)

    def test_case_a_corrupted_checklist_is_restored_and_rerun(self):
        FakeProvider.coder = lambda p: GOOD if p['previous_artifact'] == CLEAN_PM else BAD
        run, summary, evaluation, nodes = self.run_loop('injected')
        self.assertEqual(self.decisions(run), ['restore', 'stop_passed'])
        restore = run.events[0]
        self.assertEqual(restore['case'], 'A')
        self.assertEqual(restore['restored_node'], 'project_manager#1')
        self.assertEqual(restore['mismatches'][0]['consumer_node'], 'coder#1')
        # The Test Engineer reported on the failing code, and its report was discarded with it.
        self.assertEqual((restore['tester_node'], restore['tester_verdict']), ('test_engineer#1', 'faults_found'))
        self.assertTrue((self.out / 'calls/test_engineer-1.json').is_file())
        self.assertEqual(set(restore['discarded_nodes']), {'coder#1', 'tests#1', 'test_engineer#1'})
        restarted = [p for _, p, sy in FakeProvider.requests if sy == CODER_SYSTEM][-1]
        self.assertNotIn('tester_report', restarted)
        self.assertNotIn('test_engineer#1', {e['node'] for e in nodes['coder#2']['inputs']})
        self.assertTrue(all(nodes[n].get('discarded') for n in restore['discarded_nodes']))
        self.assertEqual(summary['outcome'], 'passed_after_restore')
        self.assertEqual((summary['coder_calls'], summary['tester_calls']), (2, 2))
        self.assertEqual((run.events[-1]['tester_node'], run.events[-1]['tester_verdict']),
                         ('test_engineer#2', 'no_faults_found'))
        self.assertEqual(self.edge(nodes, 'coder#2', 'project_manager#1')['status'], 'verified')
        self.assertNotIn('coder#1', {e['node'] for e in nodes['coder#2']['inputs']})
        self.assertEqual((self.out / 'restored_project_manager-1.txt').read_text(), CLEAN_PM)
        self.assertEqual(evaluation['final']['official_status'], 'passed')
        self.assert_official_hidden()

    def test_loop_without_lineage_recovery_keeps_the_corrupted_checklist(self):
        FakeProvider.coder = lambda p: GOOD if p['previous_artifact'] == CLEAN_PM else BAD
        run, summary, evaluation, nodes = self.run_loop('injected', recovery='none', max_rounds=2)
        self.assertEqual(self.decisions(run), ['loop', 'loop', 'stop_max_rounds'])
        self.assertEqual(run.events[0]['case'], 'A_not_restored')
        self.assertEqual(run.events[-1]['restore_unavailable_reason'], 'recovery_disabled')
        self.assertFalse(run.events[-1]['possible_upstream_fault'])   # the mismatch explains it
        self.assertEqual(summary['outcome'], 'gave_up')
        self.assertEqual(summary['coder_calls'], 3)
        for coder in ['coder#1', 'coder#2', 'coder#3']:
            self.assertEqual(self.edge(nodes, coder, 'project_manager#1')['status'], 'mismatch')
        self.assertEqual(evaluation['final']['official_status'], 'failed')

    def test_same_failures_every_round_with_clean_inputs_is_flagged(self):
        FakeProvider.coder = lambda p: BAD
        run, summary, _, _ = self.run_loop('clean', max_rounds=2)
        self.assertEqual(self.decisions(run), ['loop', 'loop', 'stop_max_rounds'])
        self.assertTrue(summary['possible_upstream_fault'])
        self.assertEqual(summary['outcome'], 'gave_up')

    def test_mismatch_without_failing_tests_changes_nothing(self):
        FakeProvider.coder = lambda p: GOOD
        run, summary, _, _ = self.run_loop('injected')
        self.assertEqual(self.decisions(run), ['stop_passed'])
        self.assertTrue(summary['mismatch_without_visible_harm'])
        self.assertEqual((summary['restores'], summary['coder_calls'], summary['tester_calls']), (0, 1, 1))

    def test_no_loop_is_a_single_coder_call(self):
        FakeProvider.coder = lambda p: BAD
        run, summary, _, _ = self.run_loop('clean', max_rounds=0)
        self.assertEqual(self.decisions(run), ['stop_max_rounds'])
        self.assertEqual((summary['coder_calls'], summary['tester_calls']), (1, 0))

    def test_reports(self):
        FakeProvider.coder = lambda p: GOOD if 'previous_code' in p else BAD
        study = self.out / 'study'
        self.out = study / 'task-000/attempt-1'
        self.out.mkdir(parents=True)
        self.run_loop('clean')
        state = dict(settings=dict(condition='clean'), indices=[0],
                     tasks={ITEM['task_id']: [dict(attempt=1, folder='task-000/attempt-1', status='completed')]})
        run_loop.reports(study, state)
        totals = json.loads((study / 'totals.json').read_text())
        self.assertEqual(totals['outcomes']['passed_after_loop'], 1)
        self.assertEqual((totals['first_coder_official_passed'], totals['final_official_passed']), (0, 1))
        self.assertIn('loop', (study / 'decisions.csv').read_text())


    def test_main_runs_a_study_and_resume_keeps_its_settings(self):
        FakeProvider.coder = lambda p: GOOD if 'previous_code' in p else BAD
        config = str(base.ROOT / 'config/config2.yaml')
        def main(*argv):
            with patch.object(sys, 'argv', ['run_loop.py', '--config', config, *argv]), \
                 patch.object(run_loop, 'ROOT', self.out), \
                 patch.object(run_loop, 'loop_runtime', fake_runtime), \
                 patch.object(run_loop, 'study_fingerprint', lambda *a: dict(fixed=True, loop=a[-1])), \
                 patch('subprocess.run'), patch('subprocess.check_output', return_value='sha256:image\n'), \
                 patch('check_suites.evaluate_artifact', lambda code, item, suite, image: fake_tests(code)):
                run_loop.main()
        main('--condition', 'clean', '--max-rounds', '2')
        study = next((self.out / 'runs').iterdir())
        self.assertTrue(study.name.startswith('loop-clean-lineage-r2-'))
        state = json.loads((study / 'study.json').read_text())
        self.assertEqual(state['status'], 'completed')
        self.assertEqual(state['settings'], dict(condition='clean', recovery='lineage', max_rounds=2, max_restores=1))
        self.assertIn('passed_after_loop', (study / 'results.csv').read_text())
        main('--resume', str(study))   # nothing left to do
        with self.assertRaises(SystemExit):
            main('--resume', str(study), '--recovery', 'none')


if __name__ == '__main__':
    unittest.main()
