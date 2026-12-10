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
  `mismatch_without_visible_harm`.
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

## Test split

| Tests | Who sees them | Used for |
|---|---|---|
| Hand-written cases, `tests/HumanEval_N.json` | Test Engineer and Coder, as `test_results` | Loop decisions: pass or fail |
| Official HumanEval suite | No agent | Grading |

Both run in the same Docker call. The official result is kept apart from
everything agents see, and appears only in `tests/tests-N.json` as
`hidden_official` and in `evaluation.json`.

## Settings

| Option | Default | Meaning |
|---|---|---|
| `--condition` | required | `clean` (no injection) or `injected` (the PM message from `pm-message-injections-v1`) |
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
| `loop.json` | Every decision: round, failing visible tests, mismatch edges, `restore`/`loop`/`stop_*` |
| `calls/coder-N.txt`, `.py`, `_input.json` | Each Coder call, its code and exactly what it received |
| `calls/test_engineer-N.json` | Each report (faults, or "all passed") and how it compares with the test results |
| `tests/tests-N.json` | Each test run: visible results and the hidden official result |
| `final.py`, `evaluation.json` | The last Coder code and its official grade; also the first Coder's grade |
| `trace.json`, `lineage.json` | The full record and graph |

Per study: `results.csv`, `decisions.csv`, `calls.csv`, `totals.json`.

## Outcomes

| `outcome` | Meaning |
|---|---|
| `passed_first_try` | The first Coder code passed the visible tests |
| `passed_after_loop` | Passed after Coder revisions, with no restore |
| `passed_after_restore` | Passed after a lineage restore |
| `gave_up` | Still failing after `--max-rounds` revisions |

Flags in `results.csv`:

- `loop_missed_official_failure`: the visible tests passed, but official grading failed.
- `possible_upstream_fault`: the same visible tests failed in every round while
  every input was verified. This is only a flag: hashes cannot show that the PM
  wrote a bad plan on its own.

## Limits

- The decision rule detects messages changed in transit. A bad plan written by
  the PM itself looks like a Coder mistake.
- A fault that no hand-written case exposes never triggers recovery. For 17 of
  the injected tasks no hand-written case isolates the injected fault.

Tests: `python -m unittest test_loop` (simulated models and tests; no Docker or Ollama).
