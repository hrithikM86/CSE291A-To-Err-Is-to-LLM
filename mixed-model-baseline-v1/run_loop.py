"""Coder <-> Test Engineer feedback loop with dependency-aware recovery.

Reuses the recorded upstream calls (Product Manager, Architect, Project Manager)
of a completed baseline study, exactly as run_pm_replay.py does, then runs

    coder#1 -> tests#1 -> [test_engineer#1 -> coder#2 -> tests#2 -> ...]

Every call and every test run is its own lineage node, so the loop unrolls into
an acyclic graph. Lineage only records: a changed message never stops the run.
The single decision point is a failing test run. At that moment:

    some ancestor edge of the failing Coder node is a mismatch
        -> Case A, corrupted input: restore the producer's own recorded output
           (hash-checked against lineage), discard every node built on the
           corrupted message (graph.affected), restart the loop from there.
    every ancestor edge is verified
        -> Case B, the Coder's own mistake: the Test Engineer reports the
           faults and the Coder revises its code.

Tests, as in real development: every test, official HumanEval and the
hand-written cases in tests/HumanEval_N.json, counts. Any failure sends the code
back, and the loop ends only when all tests pass. Each failure is reported like a
test runner's terminal output (test_feedback.py): what was expected, what was
received, and where it failed. Pass/fail comes from the unchanged
check_suites.evaluate_artifact, so grades mean what they did in earlier studies.
The first Coder's grade, taken before any feedback, is recorded separately.

    python run_loop.py --condition clean
    python run_loop.py --condition injected --recovery none --max-rounds 3
    python run_loop.py --resume runs/loop-injected-lineage-r3-TIMESTAMP

Baseline files, lineage.py, the other runners and the tests are never edited.
"""
import argparse
import ast
import asyncio
import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import time
import traceback

import run_baseline as base
import run_pm_replay as replay
import code_faults
from lineage import CallRecorder, instructions_text, sha256_text
from runtime_utils import close_model_clients, save
from test_feedback import format_feedback
from tester_diagnosis import DIAGNOSE_GUIDANCE, FAILING, check_report

ROOT = base.ROOT
ROLES = base.ROLES
UPSTREAM = ROLES[:3]
SCHEMA = 'mixed-loop-study/v1'
CONDITIONS = ('clean', 'injected', 'code_fault')
MAX_MUTATION_TRIES = 12
RECOVERY = ('lineage', 'none')
DEFAULT_BASELINE = ROOT / 'runs/baseline-20261030T082523974587Z'
DEFAULT_INJECTIONS = ROOT / 'pm-message-injections-v1'
TESTS = dict(shown_to_agents='official_humaneval_and_hand_written_cases',
             loop_ends_when='all tests pass', failure_details='expected, received, where it failed',
             grading='official_humaneval', first_coder_grade='before any test feedback')

# Sent in the Coder's message (not its system instructions), so every Coder call
# keeps the same recorded instructions and model settings.
REVISION_REQUEST = """This is a revision. previous_code is your earlier code for
this function. The project's tests were run on it: test_results lists each test
and its outcome, and tester_report is the Test Engineer's analysis of the
failures. Return a corrected, complete Python source file."""


# ------------------------------------------------------------ lineage queries
def upstream_mismatches(graph, node_id):
    """Mismatched delivery edges among the ancestors of node_id, earliest producer first.

    Only edges the node actually depends on are considered. Configuration nodes
    are excluded, as in recover_pm.lineage_suspects. Reads records only.
    """
    found, seen, stack = [], set(), [node_id]
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        for edge in graph.nodes[current]['inputs']:
            producer = graph.nodes[edge['node']]
            if (edge['status'] == 'mismatch' and producer['kind'] != 'configuration'
                    and 'role' in producer):
                found.append(dict(producer_node=producer['id'], producer=producer['role'],
                                  consumer_node=current, via=edge.get('via'),
                                  sent_sha256=edge.get('sent_sha256'),
                                  received_sha256=edge.get('received_sha256')))
            stack.append(edge['node'])
    found.sort(key=lambda e: (graph.nodes[e['producer_node']]['seq'], graph.nodes[e['consumer_node']]['seq']))
    return found


def official_check(result):
    return next(c for c in result['checks'] if c['kind'] == 'official')


def outcome_label(passed, restores, revisions):
    if not passed:
        return 'gave_up'
    if restores:
        return 'passed_after_restore'
    return 'passed_after_loop' if revisions else 'passed_first_try'


def loop_runtime(runtime=None):
    """Five-role runtime whose Test Engineer reports faults instead of returning code."""
    runtime = runtime or base.runtime_modules()
    specs = [(n, t, DIAGNOSE_GUIDANCE if n == 'test_engineer' else g) for n, t, g in runtime['specs']]
    return dict(runtime, specs=specs)


# ------------------------------------------------------------------ one task
class LoopRun:
    def __init__(self, configs, item, entry, baseline, package, out, runtime, suite, run_tests,
                 condition, recovery, max_rounds, max_restores, inject_round=None):
        if condition not in CONDITIONS or recovery not in RECOVERY:
            raise ValueError('Unknown condition or recovery setting.')
        if (condition == 'code_fault') != (inject_round is not None) or (inject_round is not None and inject_round < 2):
            raise ValueError('code_fault needs inject_round >= 2 (a revision Coder); other conditions take none.')
        if max_rounds < 0 or max_restores < 0:
            raise ValueError('max_rounds and max_restores must be non-negative.')
        self.configs, self.item, self.entry, self.out = configs, item, entry, out
        self.baseline, self.package, self.runtime, self.suite = baseline, package, runtime, suite
        self.run_tests = run_tests
        self.condition, self.recovery = condition, recovery
        self.max_rounds, self.max_restores = max_rounds, max_restores
        self.inject_round = inject_round
        self.fault = None          # the code fault, once decided
        self.specs = {n: (t, g) for n, t, g in runtime['specs']}
        self.events = []
        self.test_runs = []

    # -- setup
    def prepare(self):
        out, item = self.out, self.item
        src, original, changed = replay.validate_task(self.baseline, self.package, self.entry, item)
        self.src, self.original = src, original
        self.graph = replay.restore_upstream_graph(original, replay.read_json(src / 'lineage.json'))
        self.recorder = CallRecorder(self.graph)
        injected = self.condition == 'injected'
        clean_checklist = original['stages'][2]['original_output']
        self.delivered = changed if injected else clean_checklist
        coder_input = replay.read_json(src / 'coder_input.json')
        self.coder_payload = coder_input['payload']
        replay.require_equal(self.coder_payload['previous_stage'], 'project_manager', 'Coder input stage')
        self.coder_instructions = coder_input['system_messages']
        self.trace = dict(schema_version='mixed-loop/v1', experiment='coder_tester_loop',
            condition=self.condition, recovery=self.recovery, max_rounds=self.max_rounds,
            max_restores=self.max_restores, inject_round=self.inject_round, tests=TESTS, task_id=item['task_id'],
            entry_point=item['entry_point'], specification=item['prompt'],
            dataset_sha256=original['dataset_sha256'], model_config=copy.deepcopy(original['model_config']),
            role_model_configs={r: base.settings(c) for r, c in self.configs.items()},
            status='running', stages=[], new_inference=[], evaluation_file='evaluation.json',
            generated_code_executed_by_agents=False, baseline_source=str(src),
            source_trace_sha256=base.sha(src / 'trace.json'),
            source_lineage_sha256=base.sha(src / 'lineage.json'))
        if injected:
            self.trace['intervention'] = dict(target='project_manager', kind='message_substitution',
                source='assistant_authored_pm_package', original_sha256=self.entry['original_pm']['sha256'],
                delivered_sha256=self.entry['corrupted_pm']['sha256'], delivered_every_coder_round=True)
        if self.condition == 'code_fault':
            self.trace['intervention'] = dict(target='coder', kind='code_mutation', coder_call=self.inject_round,
                delivered_to=['tests', 'test_engineer', 'next coder as previous_code'], status='not_reached',
                selection='first seeded single-node mutation that makes a test fail which the clean code passes')
        for folder in ('calls', 'tests'):
            (out / folder).mkdir(parents=True, exist_ok=True)
        for name in ('trace.json', 'lineage.json', 'evaluation.json'):
            shutil.copy2(src / name, out / ('baseline_' + name))
        shutil.copy2(src / 'coder.py', out / 'baseline_coder.py')
        for role in UPSTREAM:
            shutil.copy2(src / f'{role}.txt', out / f'{role}.txt')
            stage = copy.deepcopy(next(s for s in original['stages'] if s['stage'] == role))
            stage.update(execution='reused', generation_reused=True, source_folder=str(src))
            if role == 'project_manager':
                (out / 'project_manager_original.txt').write_text(clean_checklist, encoding='utf-8')
                (out / 'project_manager_delivered.txt').write_text(self.delivered, encoding='utf-8')
                if injected:
                    stage.update(execution='reused_with_message_substitution', delivered_output=self.delivered)
            self.trace['stages'].append(stage)
        self.save()

    def save(self):
        base.save_trace(self.out, self.trace, self.graph)
        save(self.out / 'loop.json', dict(task_id=self.item['task_id'], condition=self.condition,
            recovery=self.recovery, max_rounds=self.max_rounds, max_restores=self.max_restores,
            inject_round=self.inject_round, code_fault=self.fault,
            tests=TESTS, events=self.events))

    # -- one model call
    async def call(self, name, payload, routes, round_no, restart):
        config = self.configs[name]
        title, guidance = self.specs[name]
        action = self.runtime['Action'](guidance=guidance, config=config)
        initial_provider = action.llm
        role = self.runtime['Role'](name=name, profile=title,
            goal='Produce a correct solution to the supplied function specification.',
            actions=[action], config=config)
        instructions = [role.actions[0].prefix, guidance]
        if name == 'coder':
            replay.require_equal(instructions, self.coder_instructions, 'Coder system instructions')
        self.graph.add_source(f'instructions:{name}', instructions_text(instructions), kind='configuration')
        stage = dict(stage=name, round=round_no, restart=restart, depends_on=[r[0] for r in routes],
                     guidance=guidance, role_prefix=role.actions[0].prefix, input=copy.deepcopy(payload),
                     model_config=base.settings(config), status='running', execution='rerun',
                     generation_reused=False)
        self.trace['stages'].append(stage)
        first_node = len(self.graph.nodes)
        started = time.perf_counter()
        before = action.llm.get_costs()
        try:
            print(f'Running {name} (restart {restart}, round {round_no}): {config.llm.model}', flush=True)
            with self.graph.model_scope(name), self.recorder.routing(routes):
                response = await role.run(json.dumps(payload))
            if response is None or not response.content.strip():
                raise RuntimeError('Role returned no usable output.')
            text = response.content
            new = [n for n in list(self.graph.nodes)[first_node:]
                   if self.graph.nodes[n].get('role') == name and self.graph.nodes[n]['kind'] == 'model_call']
            if not new:
                raise RuntimeError(f'{name}: the model call was not recorded in lineage.')
            node_id = new[-1]
            stage.update(status='completed', node=node_id, original_output=text, delivered_output=text)
            label = node_id.replace('#', '-')
            (self.out / 'calls' / f'{label}.txt').write_text(text, encoding='utf-8')
            save(self.out / 'calls' / f'{label}_input.json', dict(payload=payload, system_messages=instructions,
                 model_config=base.settings(config), routes=[[r[0], r[2]] for r in routes]))
            return node_id, text, stage
        except BaseException as exc:
            stage.update(status='error', error=f'{type(exc).__name__}: {exc}')
            raise
        finally:
            after = action.llm.get_costs()
            stage['elapsed_seconds'] = round(time.perf_counter() - started, 3)
            stage['reported_prompt_tokens'] = after.total_prompt_tokens - before.total_prompt_tokens
            stage['reported_completion_tokens'] = after.total_completion_tokens - before.total_completion_tokens
            stage['reported_total_tokens'] = stage['reported_prompt_tokens'] + stage['reported_completion_tokens']
            self.trace['new_inference'].append(dict(model=config.llm.model, node=stage.get('node'), **{
                k: stage.get(k) for k in ['stage', 'round', 'restart', 'status', 'elapsed_seconds',
                   'reported_prompt_tokens', 'reported_completion_tokens', 'reported_total_tokens']}))
            for node in list(self.graph.nodes.values())[first_node:]:
                node.update(trace_stage=len(self.trace['stages']) - 1, execution='rerun',
                            round=round_no, restart=restart)
            try:
                self.save()
            finally:
                await close_model_clients([initial_provider, action.llm, role.llm])

    async def coder(self, checklist, round_no, restart, previous=None):
        payload = copy.deepcopy(self.coder_payload)
        payload['previous_artifact'] = checklist
        routes = [('specification', payload['original_specification'], 'original_specification'),
                  ('project_manager', checklist, 'previous_artifact')]
        if previous is not None:
            payload.update(revision_request=REVISION_REQUEST, previous_code=previous['code'],
                           tester_report=previous['report'], test_results=previous['results'])
            self.graph.add_source('revision_request', REVISION_REQUEST, kind='configuration')
            routes += [('coder', previous['code'], 'previous_code'),
                       ('test_engineer', previous['report'], 'tester_report'),
                       ('tests', previous['results'], 'test_results'),
                       ('revision_request', REVISION_REQUEST, 'revision_request')]
        node_id, text, stage = await self.call('coder', payload, routes, round_no, restart)
        code = self.runtime['unwrap'](text)
        (self.out / 'calls' / f"{node_id.replace('#', '-')}.py").write_text(code, encoding='utf-8')
        try:
            tree = ast.parse(code)
            stage['syntax_check'] = 'passed'
            stage['entry_point_found'] = any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.name == self.item['entry_point'] for n in tree.body)
        except SyntaxError as exc:
            stage.update(syntax_check='failed', syntax_error=str(exc))
        self.save()
        return node_id, text, code

    async def tester(self, coder_node, coder_text, results_text, result_view, round_no, restart):
        payload = dict(original_specification=self.item['prompt'], previous_stage='coder',
                       previous_artifact=coder_text, test_results=results_text)
        routes = [('specification', self.item['prompt'], 'original_specification'),
                  ('coder', coder_text, 'previous_artifact'),
                  ('tests', results_text, 'test_results')]
        node_id, text, stage = await self.call('test_engineer', payload, routes, round_no, restart)
        checks, report = check_report(text, result_view)
        stage['report_checks'] = checks
        save(self.out / 'calls' / f"{node_id.replace('#', '-')}.json",
             dict(tested_coder_node=coder_node, report=report, raw_output=text, checks=checks))
        self.save()
        return node_id, text, checks

    # -- one test run (not a model call; recorded as its own lineage node)
    async def test(self, coder_node, coder_text, code, round_no, restart):
        started = time.perf_counter()
        result, details = await asyncio.to_thread(self.run_tests, code)
        seconds = round(time.perf_counter() - started, 3)
        if any(c['status'] not in ('passed',) + FAILING for c in result['checks']):
            raise RuntimeError('Docker test run unresolved; rerun this task with --resume.')
        text = format_feedback(result, details, self.item, self.suite)
        inputs = self.graph.check_inputs([('coder', coder_text, 'tested_code')])
        replay.require_equal(inputs[0]['node'], coder_node, 'Tested Coder node')
        node_id = self.graph.start_call('tests', inputs, kind='test_execution',
                                        suite='official_humaneval+hand_written_additional',
                                        code_sha256=sha256_text(code), round=round_no, restart=restart)
        self.graph.finish_call(node_id, output=text, docker_seconds=seconds)
        failing = sorted(c['name'] for c in result['checks'] if c['status'] in FAILING)
        official = official_check(result)
        run = dict(node=node_id, coder_node=coder_node, round=round_no, restart=restart,
                   code_sha256=sha256_text(code), docker_seconds=seconds, total=len(result['checks']),
                   failing_tests=failing, passed=not failing,
                   official=dict(status=official['status'], error=official.get('error')))
        save(self.out / 'tests' / f"{node_id.replace('#', '-')}.json",
             dict(run, checks=result['checks'], failure_details=details, text_given_to_agents=text))
        self.test_runs.append(run)
        self.save()
        return node_id, text, result, run

    def clean_output(self, producer_node):
        """The producer's own recorded output, verified against its lineage hash."""
        node = self.graph.nodes[producer_node]
        stage = next((s for s in self.trace['stages'] if s.get('node') == producer_node), None)
        if stage is None and node.get('role') in UPSTREAM:
            stage = next((s for s in self.original['stages'] if s['stage'] == node['role']), None)
        if stage is None:
            raise RuntimeError(f'No recorded output to restore for {producer_node}.')
        text = stage['original_output']
        replay.require_equal(sha256_text(text), node.get('output_sha256'), f'{producer_node} restored output hash')
        return text

    async def deliver(self, coder_node, coder_text, code):
        """What the test run and Test Engineer receive from coder_node: its output, or a code fault."""
        if (self.condition != 'code_fault' or self.fault is not None
                or self.graph.nodes[coder_node]['call'] != self.inject_round):
            return coder_text, code
        clean, _ = await asyncio.to_thread(self.run_tests, code, False)
        if any(c['status'] not in ('passed',) + FAILING for c in clean['checks']):
            raise RuntimeError('Docker test run unresolved while choosing the code fault; resume the study.')
        clean_failing = {c['name'] for c in clean['checks'] if c['status'] in FAILING}
        tries = []
        for description, mutated in code_faults.mutants(code, f"{self.item['task_id']}:{coder_node}")[:MAX_MUTATION_TRIES]:
            result, _ = await asyncio.to_thread(self.run_tests, mutated, False)
            if any(c['status'] not in ('passed',) + FAILING for c in result['checks']):
                tries.append(dict(mutation=description, unresolved=True))
                continue
            newly = sorted({c['name'] for c in result['checks'] if c['status'] in FAILING} - clean_failing)
            tries.append(dict(mutation=description, newly_failing=newly))
            if newly:
                self.fault = dict(status='delivered', coder_node=coder_node, mutation=description,
                                  newly_failing_tests=newly, original_sha256=sha256_text(coder_text),
                                  delivered_sha256=sha256_text(mutated), tries=tries,
                                  clean_failing_tests=sorted(clean_failing))
                (self.out / 'code_fault.diff').write_text(code_faults.diff(code, mutated) + '\n', encoding='utf-8')
                (self.out / f"{coder_node.replace('#', '-')}_delivered.py").write_text(mutated, encoding='utf-8')
                break
        else:
            self.fault = dict(status='no_harmful_mutation', coder_node=coder_node, tries=tries,
                              clean_failing_tests=sorted(clean_failing))
        self.trace['intervention'].update(status=self.fault['status'], coder_node=coder_node,
                                          mutation=self.fault.get('mutation'))
        save(self.out / 'code_fault.json', self.fault)
        self.save()
        if self.fault['status'] != 'delivered':
            return coder_text, code
        return mutated, mutated

    # -- the loop
    async def run(self):
        self.prepare()
        started = time.perf_counter()
        restart = restores = revisions = 0
        checklist = self.delivered
        history = []   # failing tests per round since the last restart
        try:
            with self.recorder.recording(**self.runtime.get('recording', {})):
                coder_node, coder_text, code = await self.coder(checklist, 1, restart)
                while True:
                    round_no = revisions + 1
                    # sent/tested: what consumers of coder_node receive (a code fault, if injected).
                    sent, tested = await self.deliver(coder_node, coder_text, code)
                    tests_node, results, view, run = await self.test(coder_node, sent, tested, round_no, restart)
                    history.append(run['failing_tests'])
                    # Everything the failing test run depends on: the code it received and its ancestors.
                    bad = upstream_mismatches(self.graph, tests_node)
                    event = dict(restart=restart, round=round_no, coder_node=coder_node, tests_node=tests_node,
                                 failing_tests=run['failing_tests'], mismatches=bad)
                    if run['passed']:
                        # The Test Engineer still reports: all tests passed, no further action.
                        tester_node, _, checks = await self.tester(coder_node, sent, results, view,
                                                                   round_no, restart)
                        self.events.append(dict(event, decision='stop_passed', tester_node=tester_node,
                                                tester_verdict=checks.get('verdict'),
                                                tester_verdict_matches_tests=checks.get('verdict_matches_tests'),
                                                mismatch_without_test_failure=bool(bad)))
                        break
                    if bad and self.recovery == 'lineage' and restores < self.max_restores:
                        # Case A: the failing test run was built on a corrupted delivery.
                        source = bad[0]['producer_node']
                        clean = self.clean_output(source)
                        # The Test Engineer reports for the record. Its report is built on the
                        # corrupted delivery too, so it is discarded and never passed on.
                        tester_node, _, checks = await self.tester(coder_node, sent, results, view,
                                                                   round_no, restart)
                        discarded = self.graph.affected(source)
                        restores += 1
                        for node_id in discarded:
                            self.graph.nodes[node_id]['discarded'] = dict(by_restore=restores, restored_node=source)
                        (self.out / f'restored_{source.replace("#", "-")}.txt').write_text(clean, encoding='utf-8')
                        code_restore = self.graph.nodes[source].get('role') == 'coder'
                        self.events.append(dict(event, decision='restore', case='A', restored_node=source,
                                                restore_kind='coder_output' if code_restore else 'checklist',
                                                tester_node=tester_node, tester_verdict=checks.get('verdict'),
                                                tester_verdict_matches_tests=checks.get('verdict_matches_tests'),
                                                discarded_nodes=discarded))
                        restart += 1
                        history = []
                        if code_restore:
                            # The Coder's own output was fine: deliver it and test it again. No Coder call.
                            replay.require_equal(source, coder_node, 'Restored Coder node')
                            coder_text, code = clean, self.runtime['unwrap'](clean)
                            continue
                        revisions = 0
                        checklist = clean
                        coder_node, coder_text, code = await self.coder(checklist, 1, restart)
                        continue
                    if revisions >= self.max_rounds:
                        same = len(history) > 1 and all(h == history[0] for h in history)
                        self.events.append(dict(event, decision='stop_max_rounds',
                            possible_upstream_fault=bool(same and not bad),
                            restore_unavailable_reason=self._no_restore_reason(bad, restores)))
                        break
                    # Case B (or a mismatch with recovery unavailable): loop back to the Coder.
                    tester_node, report, checks = await self.tester(coder_node, sent, results, view, round_no, restart)
                    self.events.append(dict(event, decision='loop', case='B' if not bad else 'A_not_restored',
                        tester_node=tester_node, tester_verdict=checks.get('verdict'),
                        tester_verdict_matches_tests=checks.get('verdict_matches_tests'),
                        restore_unavailable_reason=self._no_restore_reason(bad, restores)))
                    revisions += 1
                    coder_node, coder_text, code = await self.coder(checklist, revisions + 1, restart,
                        previous=dict(code=sent, report=report, results=results))
            self.trace['status'] = 'completed'
        except BaseException as exc:
            self.trace.update(status='error', error=f'{type(exc).__name__}: {exc}')
            raise
        finally:
            self.trace['new_generation_wall_seconds'] = round(time.perf_counter() - started, 3)
            self.save()
        passed = self.test_runs[-1]['passed']
        last = self.events[-1]
        (self.out / 'final.py').write_text(tested, encoding='utf-8')
        if self.condition == 'code_fault' and self.fault is None:
            self.fault = dict(status='not_reached', reason=f'the loop ended before coder#{self.inject_round}')
            save(self.out / 'code_fault.json', self.fault)
        summary = dict(outcome=outcome_label(passed, restores, revisions), loop_passed=passed,
                       restores=restores, revisions=revisions, final_coder_node=coder_node,
                       coder_calls=sum(s['stage'] == 'coder' for s in self.trace['new_inference']),
                       tester_calls=sum(s['stage'] == 'test_engineer' for s in self.trace['new_inference']),
                       test_runs=len(self.test_runs),
                       mismatch_seen=any(e['mismatches'] for e in self.events),
                       mismatch_without_test_failure=bool(last.get('mismatch_without_test_failure')),
                       possible_upstream_fault=bool(last.get('possible_upstream_fault')),
                       code_fault=(self.fault or {}).get('status'), code_fault_mutation=(self.fault or {}).get('mutation'),
                       restore_kinds=[e['restore_kind'] for e in self.events if e.get('restore_kind')])
        self.trace['loop_summary'] = summary
        self.save()
        return summary

    @staticmethod
    def _no_restore_reason(bad, restores):
        return None if not bad else ('recovery_disabled' if restores == 0 else 'max_restores_reached')


def grade(run, summary, out):
    """Official HumanEval grade of the final code (its last test run) and of the first Coder code."""
    final, first = run.test_runs[-1], run.test_runs[0]
    code = (out / 'final.py').read_text(encoding='utf-8')
    replay.require_equal(sha256_text(code), final['code_sha256'], 'Final code hash')
    evaluation = dict(task_id=run.item['task_id'], grading='official_humaneval', tests=TESTS,
        final=dict(official_status=final['official']['status'], code_sha256=final['code_sha256'],
                   source_file='final.py', tests_node=final['node'], coder_node=final['coder_node']),
        first_coder=dict(official_status=first['official']['status'], code_sha256=first['code_sha256'],
                         coder_node=first['coder_node']),
        loop_summary=summary)
    save(out / 'evaluation.json', evaluation)
    return evaluation


# ---------------------------------------------------------------- the study
def study_fingerprint(baseline, package, entries, items, indices, config, configs, image, settings):
    snapshot = replay.fingerprint(baseline, package, entries, items, indices, config, configs, image)
    for name in [Path(__file__).name, 'tester_diagnosis.py', 'test_feedback.py', 'code_faults.py',
                 'run_pm_replay.py', 'false_positives.py']:
        snapshot['files'][name] = base.sha(ROOT / name)
    snapshot['loop'] = settings
    return snapshot


def reports(folder, state):
    results, decisions, calls = [], [], []
    for task_id, attempts in state['tasks'].items():
        if not attempts:
            continue
        for attempt in attempts:
            path = folder / attempt['folder'] / 'trace.json'
            if path.is_file():
                trace = json.loads(path.read_text())
                calls += [dict(task_id=task_id, attempt=attempt['attempt'], **c) for c in trace.get('new_inference', [])]
        latest = attempts[-1]
        out = folder / latest['folder']
        row = dict(task_id=task_id, attempt=latest['attempt'], execution=latest['status'])
        evaluation = out / 'evaluation.json'
        if evaluation.is_file():
            e = json.loads(evaluation.read_text())
            row.update(e['loop_summary'], first_coder_official=e['first_coder']['official_status'],
                       final_official=e['final']['official_status'])
        loop = out / 'loop.json'
        if loop.is_file():
            for event in json.loads(loop.read_text())['events']:
                decisions.append(dict(task_id=task_id, attempt=latest['attempt'], **{k: event.get(k) for k in [
                    'restart', 'round', 'coder_node', 'tests_node', 'tester_node', 'tester_verdict',
                    'tester_verdict_matches_tests', 'decision', 'case', 'restored_node', 'restore_kind',
                    'restore_unavailable_reason', 'possible_upstream_fault', 'mismatch_without_test_failure']},
                    failing_tests=json.dumps(event['failing_tests']),
                    mismatch_edges=json.dumps([f"{m['producer_node']}->{m['consumer_node']}" for m in event['mismatches']]),
                    discarded_nodes=json.dumps(event.get('discarded_nodes', []))))
        results.append(row)
    base.write_csv(folder / 'results.csv', results, ['task_id', 'attempt', 'execution', 'outcome',
        'loop_passed', 'first_coder_official', 'final_official',
        'restores', 'revisions', 'coder_calls', 'tester_calls', 'test_runs', 'mismatch_seen',
        'mismatch_without_test_failure', 'possible_upstream_fault', 'code_fault', 'code_fault_mutation',
        'restore_kinds', 'final_coder_node'])
    base.write_csv(folder / 'decisions.csv', decisions, ['task_id', 'attempt', 'restart', 'round',
        'coder_node', 'tests_node', 'failing_tests', 'mismatch_edges', 'tester_node', 'tester_verdict',
        'tester_verdict_matches_tests', 'decision', 'case',
        'restored_node', 'restore_kind', 'discarded_nodes', 'restore_unavailable_reason', 'possible_upstream_fault',
        'mismatch_without_test_failure'])
    base.write_csv(folder / 'calls.csv', calls, ['task_id', 'attempt', 'stage', 'node', 'restart', 'round',
        'model', 'status', 'elapsed_seconds', 'reported_prompt_tokens', 'reported_completion_tokens',
        'reported_total_tokens'])
    graded = [r for r in results if r.get('final_official')]
    count = lambda key, value: sum(r.get(key) == value for r in graded)
    save(folder / 'totals.json', dict(settings=state['settings'], tests=TESTS,
        tasks_selected=len(state['indices']), tasks_graded=len(graded),
        first_coder_official_passed=count('first_coder_official', 'passed'),
        final_official_passed=count('final_official', 'passed'),
        outcomes={o: count('outcome', o) for o in
                  ['passed_first_try', 'passed_after_loop', 'passed_after_restore', 'gave_up']},
        restores=sum(r.get('restores') or 0 for r in graded),
        code_fault={k: count('code_fault', k) for k in ['delivered', 'no_harmful_mutation', 'not_reached']},
        possible_upstream_fault=count('possible_upstream_fault', True),
        mismatch_without_test_failure=count('mismatch_without_test_failure', True),
        recorded_model_calls=len(calls),
        reported_total_tokens=sum(c.get('reported_total_tokens') or 0 for c in calls),
        note='Agents saw every test result; first_coder_official is the grade before any feedback.'))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--condition', choices=CONDITIONS)
    parser.add_argument('--recovery', choices=RECOVERY)
    parser.add_argument('--max-rounds', type=int, help='Coder revisions after test feedback (default 3; 0 = no loop).')
    parser.add_argument('--max-restores', type=int, help='Lineage restores per task (default 1).')
    parser.add_argument('--inject-round', type=int,
                        help='code_fault only: alter the output of coder#K, K >= 2 (default 2).')
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--injections', type=Path)
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--limit', type=int, default=1)
    parser.add_argument('--resume', type=Path)
    parser.add_argument('--config', type=Path)
    parser.add_argument('--image', default='python:3.11-slim')
    args = parser.parse_args()
    from check_suites import evaluate_artifact, load_items, load_suite
    from test_feedback import failure_details
    items = load_items()
    runtime = loop_runtime()
    if args.resume:
        folder = args.resume.resolve()
        state = json.loads((folder / 'study.json').read_text())
        given = dict(condition=args.condition, recovery=args.recovery, max_rounds=args.max_rounds,
                     max_restores=args.max_restores, inject_round=args.inject_round)
        if any(v is not None and v != state['settings'][k] for k, v in given.items()):
            parser.error('A resumed study keeps its saved loop settings.')
        settings = state['settings']
        baseline, package, config = Path(state['baseline']), Path(state['injections']), Path(state['config'])
        indices = state['indices']
    else:
        if args.condition is None:
            parser.error('--condition is required for a new study.')
        settings = dict(condition=args.condition, recovery=args.recovery or 'lineage',
                        max_rounds=3 if args.max_rounds is None else args.max_rounds,
                        max_restores=1 if args.max_restores is None else args.max_restores,
                        inject_round=None)
        if settings['max_rounds'] < 0 or settings['max_restores'] < 0:
            parser.error('--max-rounds and --max-restores must be non-negative.')
        if args.condition == 'code_fault':
            settings['inject_round'] = 2 if args.inject_round is None else args.inject_round
            if settings['inject_round'] < 2:
                parser.error('--inject-round must be 2 or more: the fault goes into a revision Coder.')
            if settings['inject_round'] > settings['max_rounds'] + 1:
                parser.error('--inject-round is beyond the last Coder call that --max-rounds allows.')
        elif args.inject_round is not None:
            parser.error('--inject-round applies only to --condition code_fault.')
        baseline = (args.baseline or DEFAULT_BASELINE).resolve()
        package = (args.injections or DEFAULT_INJECTIONS).resolve()
        config = (args.config or ROOT / 'config/config2.yaml').resolve()
        if args.start < 0 or args.limit < 1 or args.start + args.limit > len(items):
            parser.error('Invalid task selection')
        indices = list(range(args.start, args.start + args.limit))
    configs = base.load_configs(config, runtime)
    _, entries = replay.load_interventions(package)
    subprocess.run(['docker', 'info'], check=True, stdout=subprocess.DEVNULL)
    image = subprocess.check_output(['docker', 'image', 'inspect', args.image, '--format', '{{.Id}}'],
                                    text=True).strip()
    snapshot = study_fingerprint(baseline, package, entries, items, indices, config, configs, image, settings)
    if args.resume:
        if state['snapshot'] != snapshot:
            raise SystemExit('Code, inputs, models or environment changed. Restore them; do not edit the checkpoint.')
    else:
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        fault = f"-k{settings['inject_round']}" if settings['inject_round'] else ''
        name = f"loop-{settings['condition']}-{settings['recovery']}-r{settings['max_rounds']}{fault}-{stamp}"
        folder = ROOT / 'runs' / name
        folder.mkdir(parents=True)
        state = dict(schema_version=SCHEMA, status='running', settings=settings, baseline=str(baseline),
                     injections=str(package), config=str(config), indices=indices, tasks={}, snapshot=snapshot)
    save(folder / 'study.json', state)
    interrupted = False
    with base.capture_console(folder), base.capture_library_log(folder, runtime), asyncio.Runner() as loop:
        print('LOOP STUDY:', folder, json.dumps(settings), flush=True)
        try:
            for i in indices:
                item = items[i]
                attempts = state['tasks'].setdefault(item['task_id'], [])
                if attempts and attempts[-1]['status'] == 'completed':
                    continue
                relative = Path(f'task-{i:03d}') / f'attempt-{len(attempts)+1}'
                out = folder / relative
                out.mkdir(parents=True)
                attempt = dict(attempt=len(attempts) + 1, folder=str(relative), status='running')
                attempts.append(attempt)
                save(folder / 'study.json', state)
                started = time.perf_counter()
                suite = load_suite(i)
                def run_tests(code, details=True, item=item, suite=suite):
                    result = evaluate_artifact(code, item, suite, image)
                    return result, failure_details(code, item, suite, result, image) if details else {}
                with base.capture_console(out), base.capture_library_log(out, runtime):
                    print('\nTASK:', item['task_id'], 'attempt', attempt['attempt'], flush=True)
                    try:
                        run = LoopRun(configs, item, entries[item['task_id']], baseline, package, out, runtime,
                                      suite, run_tests, **settings)
                        summary = loop.run(run.run())
                        evaluation = grade(run, summary, out)
                        print('outcome:', summary['outcome'], 'official:', evaluation['final']['official_status'], flush=True)
                        attempt['status'] = 'completed'
                    except Exception as exc:
                        attempt.update(status='error', error=f'{type(exc).__name__}: {exc}')
                        traceback.print_exc()
                    finally:
                        attempt['wall_seconds'] = round(time.perf_counter() - started, 3)
                        save(folder / 'study.json', state)
                        reports(folder, state)
        except KeyboardInterrupt:
            interrupted = True
            print('Stopped. Saved work is preserved; resume using this study folder.')
        finally:
            done = all((state['tasks'].get(items[i]['task_id']) or [{}])[-1].get('status') == 'completed'
                       for i in indices)
            state['status'] = 'interrupted' if interrupted else 'completed' if done else 'finished_with_errors'
            save(folder / 'study.json', state)
            reports(folder, state)
            print('STUDY STATUS:', state['status'])
            print('RESULTS:', folder, flush=True)
    if state['status'] != 'completed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
