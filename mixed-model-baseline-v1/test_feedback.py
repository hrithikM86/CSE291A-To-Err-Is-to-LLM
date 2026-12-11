"""Terminal-style failure details for the Coder/Test Engineer loop.

Pass/fail always comes from check_suites.evaluate_artifact, unchanged, so every
grade means what it meant in earlier studies. When something fails, one more
run in the same restricted Docker container (evaluate_humaneval.run_check)
re-runs only the failing checks and records, as a test runner's terminal output
would: what was expected, what was received, and where the failure occurred
(the failing assertion in the official test, and the line of the Coder's code
that raised, if it raised).

Nothing here executes generated code outside Docker.
"""
import json

from evaluate_humaneval import run_check

PREFIX = 'FEEDBACK_RESULTS_'
FAILING = ('failed', 'timeout')
CLIP = 600

# Executed only inside the restricted container. Names are given to the compiled
# sources so tracebacks can be located in the candidate or in the official test.
SCRIPT = r'''
import ast, copy, json, signal, traceback
CANDIDATE = namespace['__CANDIDATE_SOURCE__']
SOURCES = {}
def alarm_handler(signum, frame):
    raise TimeoutError('check exceeded time limit')
signal.signal(signal.SIGALRM, alarm_handler)
def compiled(source, filename):
    SOURCES[filename] = source.splitlines()
    return compile(source, filename, 'exec')
def clip(text, limit=CLIP):
    text = str(text)
    return text if len(text) <= limit else text[:limit] + '...[truncated]'
def short(value):
    return clip(repr(value))
def innermost(tb, filename):
    found = None
    for frame, lineno in traceback.walk_tb(tb):
        if frame.f_code.co_filename == filename:
            lines = SOURCES.get(filename, [])
            found = (frame, dict(file=filename, line=lineno, function=frame.f_code.co_name,
                                 code=lines[lineno - 1].strip() if 0 < lineno <= len(lines) else None))
    return found
def error_text(exc):
    return clip(type(exc).__name__ + (': ' + str(exc) if str(exc) else ''))
def fresh_candidate():
    scope = {'__name__': '<run_path>', '__file__': '/work/candidate.py'}
    exec(compiled(CANDIDATE, 'candidate.py'), scope)
    return scope[ENTRY]
def test_variables(frame):
    out = {}
    for key, value in frame.f_locals.items():
        if key == 'candidate' or callable(value) or type(value).__name__ == 'module':
            continue
        out[key] = short(value)
    return out
def explain_assert(frame, location):
    """Like a test runner's assertion report: the assertion and both sides, re-evaluated in its frame."""
    tree = ast.parse(TEST)
    node = next((n for n in ast.walk(tree) if isinstance(n, ast.Assert)
                 and n.lineno <= location['line'] <= n.end_lineno), None)
    if node is None:
        return {}
    out = dict(assertion=ast.get_source_segment(TEST, node))
    test = node.test
    if isinstance(test, ast.Compare) and len(test.ops) == 1:
        env = dict(frame.f_globals)
        env.update(frame.f_locals)
        sides = [test.left, test.comparators[0]]
        texts = [ast.get_source_segment(TEST, s) or '' for s in sides]
        try:
            signal.alarm(5)
            values = [eval(compile(ast.Expression(s), 'official_test.py', 'eval'), env) for s in sides]
            calls = ['candidate' in t for t in texts]
            if calls[0] != calls[1]:
                got = 0 if calls[0] else 1
                out.update(received=short(values[got]), expected=short(values[1 - got]),
                           received_expression=texts[got], expected_expression=texts[1 - got])
            else:
                out.update(left=short(values[0]), right=short(values[1]))
            out['comparison'] = type(test.ops[0]).__name__
        except BaseException as exc:
            out['reevaluation_error'] = error_text(exc)
        finally:
            signal.alarm(0)
    return out
rows = []
for case in CASES:
    row = dict(name=case['name'], kind='additional')
    try:
        signal.alarm(5)
        function = fresh_candidate()
        row['received'] = short(function(*copy.deepcopy(case['args'])))
    except BaseException as exc:
        row['error'] = error_text(exc)
        found = innermost(exc.__traceback__, 'candidate.py')
        if found:
            row['candidate_location'] = found[1]
    finally:
        signal.alarm(0)
    rows.append(row)
if RUN_OFFICIAL:
    row = dict(name='official_humaneval', kind='official')
    try:
        signal.alarm(20)
        function = fresh_candidate()
        test_scope = {}
        # Trusted reference globals, as in check_suites; never candidate globals.
        exec(REFERENCE, test_scope)
        exec(compiled(TEST, 'official_test.py'), test_scope)
        test_scope['check'](function)
        row['status'] = 'passed'
    except BaseException as exc:
        signal.alarm(0)
        row.update(status='timeout' if isinstance(exc, TimeoutError) else 'failed', error=error_text(exc))
        found = innermost(exc.__traceback__, 'candidate.py')
        if found:
            row['candidate_location'] = found[1]
        found = innermost(exc.__traceback__, 'official_test.py')
        if found:
            frame, location = found
            row['test_location'] = location
            row['test_variables'] = test_variables(frame)
            if isinstance(exc, AssertionError):
                row.update(explain_assert(frame, location))
    finally:
        signal.alarm(0)
    rows.append(row)
print(PREFIX + json.dumps(rows), flush=True)
'''


def failure_details(code, item, suite, result, image, timeout=120):
    """Details for the checks that failed in `result`; {} when nothing failed."""
    failing = {c['name'] for c in result['checks'] if c['status'] in FAILING}
    if not failing:
        return {}
    cases = [c for c in suite['cases'] if c['name'] in failing]
    body = (f"ENTRY = {item['entry_point']!r}\nCASES = {cases!r}\n"
            f"RUN_OFFICIAL = {'official_humaneval' in failing!r}\n"
            f"REFERENCE = {(item['prompt'] + item['canonical_solution'])!r}\nTEST = {item['test']!r}\n"
            f"CLIP = {CLIP}\nPREFIX = {PREFIX!r}\n" + SCRIPT)
    run = run_check('__CANDIDATE_SOURCE__ = ' + repr(code) + '\n', body, image, timeout)
    rows = None
    for line in run.get('stdout', '').splitlines():
        if line.startswith(PREFIX):
            rows = json.loads(line[len(PREFIX):])
    if rows is None:
        return dict(_unavailable=run['status'])
    return {row['name']: row for row in rows}


def _call_text(entry, args):
    return f"{entry}({', '.join(repr(a) for a in args)})"


def format_feedback(result, details, item, suite):
    """The text agents receive after a test run: every test, and terminal-style details for failures."""
    cases = {c['name']: c for c in suite['cases']}
    passed, failures = [], []
    for check in result['checks']:
        if check['status'] == 'passed':
            passed.append(check['name'])
            continue
        extra = details.get(check['name'], {})
        failure = dict(test=check['name'], status=check['status'])
        if check['kind'] == 'additional':
            case = cases.get(check['name'], {})
            failure.update(test_file=f"tests/HumanEval_{item['task_id'].split('/')[-1]}.json",
                           call=_call_text(item['entry_point'], case.get('args', [])),
                           expected=case.get('expected_literal'),
                           received=check.get('actual_repr') or extra.get('received'),
                           comparison=case.get('comparison'))
        else:
            failure.update(test_file='official HumanEval check()',
                           failed_at=extra.get('test_location'), assertion=extra.get('assertion'),
                           expected=extra.get('expected'), received=extra.get('received'),
                           expected_expression=extra.get('expected_expression'),
                           received_expression=extra.get('received_expression'),
                           left=extra.get('left'), right=extra.get('right'),
                           test_variables=extra.get('test_variables'))
        failure['error'] = check.get('error') or extra.get('error')
        if extra.get('candidate_location'):
            failure['raised_in_your_code_at'] = extra['candidate_location']
        failures.append({k: v for k, v in failure.items() if v not in (None, {}, '')})
    summary = dict(total=len(result['checks']), passed=len(passed), failed=len(failures))
    shown = dict(summary=summary, failures=failures, passed_tests=passed)
    if details.get('_unavailable'):
        shown['note'] = 'Failure details could not be collected for this run.'
    return json.dumps(shown, indent=1)
