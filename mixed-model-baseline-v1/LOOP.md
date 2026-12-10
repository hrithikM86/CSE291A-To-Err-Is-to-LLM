# Coder–Test Engineer loop with dependency-aware recovery

`run_loop.py` makes the Coder and Test Engineer a feedback loop and uses lineage
to decide, at every failing test run, whether to loop back to the Coder or to
recover upstream.

## Flow

The Product Manager, Architect and Project Manager calls are **reused** from the
saved baseline study, as in `run_pm_replay.py`. Then:

```text
coder#1 -> tests#1 --pass--> test_engineer#1 reports "all tests passed, no further action" -> stop
              |
             fail -> ask lineage: did any input of the failing code change in transit?
              |
              |-- yes (mismatch edge)  Case A: test_engineer#k reports (kept for the record),
              |                        restore the producer's own recorded output
              |                        (hash-checked), discard every node built on the
              |                        corrupted message, restart: coder#k -> tests#k ...
              |
              '-- no (all verified)    Case B: test_engineer#k reports the faults,
                                       coder#k+1 revises -> tests#k+1 ...
```

- Lineage only records. A changed message never stops the run. The decision is
  made only when tests fail.
- A mismatch with passing tests changes nothing; it is recorded as
  `mismatch_without_test_failure`.
- Every call and every test run is its own node (`coder#2`, `tests#2`), so the
  loop unrolls into an acyclic graph. A revision `coder#k+1` has edges to the
  exact nodes it used: `project_manager#1`, `coder#k`, `test_engineer#k`,
  `tests#k`.
- Discarded nodes stay in `lineage.json` with a `discarded` field, as evidence.
- The Test Engineer runs in diagnose mode (`tester_diagnosis.py`): it writes a
  JSON report after every test run that ends a round or the loop, and returns no
  code. With failures, the report lists the faults and the next Coder works from
  it. When all tests pass, it reports `no_faults_found` and states that no
  further action is needed. The harness, not the report, decides to stop or
  continue; `tester_verdict_matches_tests` records whether the report agreed with
  the test results. The Coder's code is the only graded artifact.
- In Case A the Test Engineer also reports on the failing code, for the record.
  That report depends on the corrupted message, so it is discarded with the
  failing code and is never given to the restarted Coder.
- The Test Engineer is not called when the round limit is reached; no later
  call would read its report.
- In the injected condition, the tampered PM message is delivered to the Coder
  in every round until a restore replaces it.

## Code fault (`--condition code_fault`)

The PM checklist stays clean. Instead, the output of a revision Coder,
`coder#K` with K ≥ 2 (`--inject-round`, default 2), is altered in transit: the
test run and the Test Engineer receive a mutated copy, and the Coder's own
output is untouched. A revision Coder only exists after `coder#1` failed its
tests (Case B), so on tasks that end earlier the fault is `not_reached`.

The fault (`code_faults.py`) is the first seeded single-node edit that makes a
test fail which the clean code passes: a flipped comparison, `+`/`-` swap,
`and`/`or` swap, removed `not`, constant `n -> n+1` or `True`/`False` swap. The
rest of the file is delivered unchanged. Choosing it takes a few extra Docker
runs, which no agent sees. If no edit breaks a test within 12 tries, nothing is
delivered (`no_harmful_mutation`).

```text
coder#2 --altered--> tests#2 (fails), test_engineer#2   mismatch on both edges
   restore coder#2's own recorded output (hash-checked); discard tests#2, test_engineer#2
   tests#3 on the clean code  ->  the loop goes on as usual
```

The Coder is not called again: its output was fine. Only the tests are run
again, and the Test Engineer reports on the new results. The round count does
not restart. With `--recovery none`, the altered code goes on to the Test
Engineer and to the next Coder as its previous code.

Recorded in `code_fault.json` (every edit tried and which tests it broke),
`code_fault.diff`, `coder-K_delivered.py`, and the `code_fault`,
`code_fault_mutation` and `restore_kinds` columns of `results.csv`.

## Tests and failure reports

As in real development, every test counts: the official HumanEval suite and the
hand-written cases in `tests/HumanEval_N.json`. Any failing test sends the code
back to the Coder; the loop ends only when all tests pass.

Each failure is reported like a test runner's terminal output
(`test_feedback.py`):

| Field | Meaning |
|---|---|
| `call` / `assertion` | The failing call (hand-written case) or the failing `assert` line (official test) |
| `expected`, `received` | The two sides of the failed comparison |
| `failed_at` | File, line and code of the failing assertion in the official test |
| `test_variables` | Values of the test's variables at that point, for asserts inside loops |
| `raised_in_your_code_at` | File, line, function and code of the Coder's line that raised, if it raised |
| `error` | The exception, e.g. `ValueError: Threshold must be positive` |

The Test Engineer's report must carry these details for each failing test, and
the Coder receives both the report and the raw results.

Pass and fail come from the unchanged `check_suites.evaluate_artifact`, so a
grade means the same as in earlier studies. Only when something fails, one more
run in the same restricted Docker container collects the details above.

Because agents see every result, the final official grade means "passes after
seeing its failures". `first_coder_official` in `results.csv` is the grade
before any feedback.

## Settings

| Option | Default | Meaning |
|---|---|---|
| `--condition` | required | `clean` (no fault), `injected` (the PM message from `pm-message-injections-v1`) or `code_fault` |
| `--inject-round` | 2 | `code_fault` only: the Coder call whose output is altered, 2 or more |
| `--recovery` | `lineage` | `none` never restores: every failure loops back to the Coder |
| `--max-rounds` | 3 | Coder revisions after test feedback; `0` = no loop |
| `--max-restores` | 1 | Lineage restores per task; the round count restarts after one |

The 2×2 experiment: loop on/off (`--max-rounds 3` or `0`) × lineage recovery
on/off (`--recovery lineage` or `none`), for each condition.

```bash
python run_loop.py --condition clean --start 0 --limit 164
python run_loop.py --condition injected --recovery none --start 0 --limit 164
python run_loop.py --resume runs/loop-injected-lineage-r3-TIMESTAMP
```

A study needs the same environment as the baseline it reuses: Docker with the
baseline's image, the same package versions and the same Ollama model digests.
These are checked when the study starts or resumes.

## Outputs

Per task (`task-NNN/attempt-N/`):

| File | Contents |
|---|---|
| `loop.json` | Every decision: round, failing tests, mismatch edges, `restore`/`loop`/`stop_*` |
| `calls/coder-N.txt`, `.py`, `_input.json` | Each Coder call, its code and exactly what it received |
| `calls/test_engineer-N.json` | Each report (faults, or "all passed") and how it compares with the test results |
| `tests/tests-N.json` | Each test run: every check, the failure details and the exact text given to agents |
| `final.py`, `evaluation.json` | The last Coder code and its official grade; also the first Coder's grade |
| `trace.json`, `lineage.json` | The full record and graph |

Per study: `results.csv`, `decisions.csv`, `calls.csv`, `totals.json`.

## Outcomes

| `outcome` | Meaning |
|---|---|
| `passed_first_try` | The first Coder code passed every test |
| `passed_after_loop` | Passed after Coder revisions, with no restore |
| `passed_after_restore` | Passed after a lineage restore |
| `gave_up` | Still failing after `--max-rounds` revisions |

Flags in `results.csv`:

- `possible_upstream_fault`: the same tests failed in every round while
  every input was verified. This is only a flag: hashes cannot show that the PM
  wrote a bad plan on its own.

## Limits

- The decision rule detects messages changed in transit. A bad plan written by
  the PM itself looks like a Coder mistake.
- A fault that no test exposes never triggers recovery.

Tests: `python -m unittest test_loop` (simulated models and tests; no Docker or Ollama).
