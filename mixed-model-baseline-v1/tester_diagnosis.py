"""Test Engineer in 'diagnose' mode: the existing tests are run, it finds the faults.

The tests are the project's original ones: the official HumanEval suite and the
hand-written additional cases in tests/HumanEval_N.json. No agent writes tests.
A language model cannot execute code, so the harness runs these tests for the
Test Engineer, in the same restricted Docker container used for grading
(check_suites.evaluate_artifact), right after the Coder. The Test Engineer then
receives the Coder's code and the results, and reports the faults behind the
failures. It does not write tests and does not change or return code, so the
Coder's code is the only graded artifact.

Note: the Test Engineer sees the same tests that grade the Coder. In the
Coder/Test Engineer loop (run_loop.py) that is intended: as in real development,
every failing test, official or hand-written, goes back to the Coder with what was
expected, what was received and where it failed (test_feedback.py).

Python 3.9 compatible. Nothing here executes generated code.
"""
import json

TESTER_MODES = ('diagnose', 'repair')
DEFAULT_TESTER_MODE = 'diagnose'
FAILING = ('failed', 'timeout')

DIAGNOSE_GUIDANCE = """The project's existing tests have already been run on
the preceding Python code by the test harness; their outcomes are in
test_results, with each failure's expected value, received value and where it
failed. Your job is to report the failures to the Coder so the code can be fixed.
Do not write new tests, and do not fix, rewrite or return any code. For each
failing test, give the test name, what was expected, what was received, where
the failure occurred (the failing assertion or call, and the line of the code
that raised, if any), and from the original specification the likely cause and
the part of the code responsible. Group failures that share one cause. If every
test passed, return verdict "no_faults_found", an empty faults list, and a
summary stating that all tests passed and no further action is needed. Do not
claim you ran anything yourself. Return only JSON, without Markdown fences or
commentary:
{"verdict": "faults_found" or "no_faults_found",
 "summary": "one or two sentences on the overall result",
 "faults": [{"failing_tests": ["test names"], "expected": "...", "received": "...",
             "failed_at": "the failing assertion or call, and the raising code line if any",
             "cause": "...", "location": "the responsible code"}]}"""


def _clip(value, limit=400):
    if value is None:
        return None
    value = str(value)
    return value if len(value) <= limit else value[:limit] + '...[truncated]'


def format_test_results(result, item, suite):
    """The text handed to the Test Engineer: every original test and its outcome.

    result is check_suites.evaluate_artifact output for the Coder's code.
    (run_loop.py uses test_feedback.format_feedback instead.)
    """
    cases = {c['name']: c for c in suite['cases']}
    additional, official = [], None
    for check in result['checks']:
        if check['kind'] == 'official':
            official = dict(name='official_humaneval', status=check['status'],
                            error=_clip(check.get('error') or check.get('reason')))
            if check['status'] != 'passed':
                # The failing assertion is usually unnamed: give the test source.
                official['test_code'] = item['test']
            continue
        case = cases.get(check['name'], {})
        additional.append(dict(
            name=check['name'], status=check['status'],
            call=f"{item['entry_point']}(*{case.get('args')!r})",
            expected=case.get('expected_literal'),
            comparison=case.get('comparison'),
            actual=_clip(check.get('actual_repr')),
            error=_clip(check.get('error') or check.get('reason'))))
    statuses = [c['status'] for c in result['checks']]
    summary = dict(total=len(statuses), passed=statuses.count('passed'),
                   failed=sum(s in FAILING for s in statuses),
                   unresolved=sum(s not in ('passed',) + FAILING for s in statuses))
    return json.dumps(dict(summary=summary, official_humaneval=official, additional_cases=additional),
                      indent=1)


def _strip_fences(text):
    text = text.strip()
    if text.startswith('```'):
        lines = text.splitlines()[1:]
        if lines and lines[-1].strip() == '```':
            lines = lines[:-1]
        text = '\n'.join(lines)
    return text.strip()


def check_report(text, result):
    """Parse the report and compare it with the actual test outcomes. Never executes code."""
    failing = sorted(c['name'] for c in result['checks'] if c['status'] in FAILING)
    out = dict(failing_tests=failing)
    try:
        report = json.loads(_strip_fences(text))
        if not isinstance(report, dict) or not isinstance(report.get('faults', []), list):
            raise ValueError('expected an object with a "faults" list')
    except ValueError as exc:
        out.update(report_valid=False, report_error=f'{type(exc).__name__}: {exc}')
        return out, None
    faults = [f for f in report.get('faults', []) if isinstance(f, dict)]
    cited = sorted({str(t) for f in faults for t in (f.get('failing_tests') or [])})
    expected_verdict = 'faults_found' if failing else 'no_faults_found'
    out.update(report_valid=True, verdict=report.get('verdict'), summary=report.get('summary'),
               fault_count=len(faults),
               verdict_matches_tests=report.get('verdict') == expected_verdict,
               failing_tests_explained=sorted(set(cited) & set(failing)),
               failing_tests_unexplained=sorted(set(failing) - set(cited)),
               cited_tests_not_failing=sorted(set(cited) - set(failing)))
    return out, report
