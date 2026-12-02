# A.1: Detection reliability and false positives

If a message changes in a way that should not matter, does lineage still report a mismatch and so send the task to recovery?

Throughout this page, **PM** means the Project Manager, the third agent. It writes the checklist that goes to the Coder.

## How the pipeline works

The example is task-016: count the distinct characters in a string, ignoring case.

### 1. `run_baseline.py`: the normal run

```text
Product Manager -> Architect -> PM -> Coder -> Test Engineer -> graded
                                 |      |            |
                       writes the     writes the   reviews the code and
                       checklist      program      returns a final version
```

The Test Engineer does not execute anything. Grading is a separate step with 4 tests that no agent sees.

The checklist says to convert the text to lowercase, and all 4 tests pass. Everything is saved. This saved run is the **baseline**.

### 2. `run_pm_replay.py`: the same task with a planted error

The first three agents' outputs are reused from the baseline. The PM's checklist is changed on its way to the Coder:

```text
PM's checklist:   convert the text to lowercase
                        |   changed on the way
Coder receives:   do not lowercase, keep case distinctions
                        v
Coder writes a wrong program -> Test Engineer reviews it -> graded
```

Two tests that passed in the baseline now fail in the Coder's program.

### 3. `lineage.py`: the record keeper

At every handoff it records a hash, a short fingerprint of the text, for what was sent and what was received. With illustrative values:

```text
PM sent:         AAA
Coder received:  BBB     not equal = mismatch
```

Lineage only records. It does not stop the run, so the Coder and Test Engineer carry on with the changed checklist.

### 4. `recover_pm_m5.py`: recovery

Recovery is started separately, after the faulty run has finished.

1. It reads the lineage record and finds the mismatch between the PM and the Coder.
2. It takes the PM's original checklist from the baseline.
3. The Coder writes a new program from it.
4. The Test Engineer reviews the new program.

The Product Manager, Architect and PM are not rerun.

Tests never trigger recovery. Only a hash mismatch does.

## What `detect_false_positives.py` does

For each task it:

1. Takes the PM's original checklist from the baseline.
2. Makes slightly changed copies of it.
3. Gives each copy to the Coder. The Test Engineer is not run.
4. Grades the Coder's program with the same tests as the baseline. If the program is identical to the baseline one, the baseline result is reused.
5. Checks whether lineage would report a mismatch.

It does not run recovery. It also scores the unchanged baseline runs and the planted errors from the replay.

### The changed copies

| Name in the results | Change |
| --- | --- |
| `trailing_newline` | blank line added at the end |
| `crlf_line_endings` | hidden line-ending characters changed |
| `strip_trailing_spaces` | spaces at the ends of lines removed |
| `collapse_blank_lines` | extra blank lines removed |
| `double_space_after_period` | two spaces after full stops |
| `bullet_marker_swap` | different bullet symbol |
| `leading_courtesy_line` | polite first line added |
| `synonym_headings` | headings reworded |

A change is skipped for a task if it has nothing to alter.

These changes are intended to be harmless. Grading shows whether each one actually was.

### Terms

| Term | Meaning |
| --- | --- |
| Exact check | Lineage as implemented in `lineage.py`. Any difference is a mismatch. |
| Whitespace-normalised check | A comparison added by this script for reference. It ignores differences in spaces and line breaks. The pipeline does not use it. |
| Alarm | The check reports a mismatch, so recovery would be triggered. |
| New failures (tests broken) | Tests that passed in the baseline and fail now. |
| False positive | The alarm fired and nothing broke. |
| False positive rate | Cases incorrectly flagged / all cases where nothing was wrong. |

### Example: task-016

| What the Coder received | Exact check | Normalised check | Tests broken (of 4) |
| --- | --- | --- | --- |
| Original checklist | silent | silent | 0 |
| Blank line added at end | alarm | silent | 0 |
| Hidden line endings changed | alarm | silent | 1 |
| Extra blank lines removed | alarm | silent | 0 |
| Two spaces after full stops | alarm | silent | 0 |
| Different bullet symbol | alarm | alarm | 0 |
| Polite first line added | alarm | alarm | 0 |
| Headings reworded | alarm | alarm | 0 |
| Planted error | alarm | alarm | 2 |

- **Blank line:** recovery would rerun the Coder and Test Engineer although nothing broke. This is a false positive.
- **Hidden line endings:** a test broke. The exact check raised the alarm and the normalised check missed it.
- **Planted error:** two tests broke and the alarm fired. This is a correct detection.

## How to test it

Run all commands from the `mixed-model-baseline-v1` folder.

The quick check needs only Python and the saved runs. The other two also need:

- Ollama running, with `qwen2.5-coder:7b` pulled
- Docker Desktop running, with the `python:3.11-slim` image pulled

### Quick check: alarms only

No model calls and no Docker.

```powershell
python detect_false_positives.py --out runs/detection_fp-check
```

It reports which cases raise an alarm. It does not say whether anything broke.

### Small test: one task

Takes a few minutes.

```powershell
python detect_false_positives.py --impact --limit 1 --out runs/detection_fp-test
```

Each changed copy prints one line:

```text
task-000 trailing_newline           identical_code  new_failures=0 (30.9s)
```

| Outcome | Meaning |
| --- | --- |
| `identical_code` | the Coder wrote the same program as in the baseline |
| `same_results` | different program, same test results |
| `improved_only` | different program that only gained passes |
| `new_failures` | at least one test that passed before now fails |

### Full run: all 164 tasks

Takes several hours.

```powershell
python detect_false_positives.py --impact --out runs/detection_fp-full
```

If it stops, run the same command again. Finished cases are skipped.

Running it with `--out runs/detection_fp-v1` reuses the saved cases and only rebuilds the summary files. Keep `--impact` in that command, so that missing cases are filled in.

Delete the `check` and `test` folders before committing.

## Where the results are

Saved results of the full run are in `runs/detection_fp-v1/`.

| File | Contents |
| --- | --- |
| `report.md` | readable tables; start here |
| `summary.json` | the same numbers in machine-readable form |
| `cases.csv` | one row per case: which check raised an alarm |
| `impact_cases.csv` | one row per changed copy: tests before and after |
| `impact_cases.jsonl` | the same rows, written during the run and used to resume |

### How the files connect

```text
impact_cases.jsonl --> impact_cases.csv   "did it break?"  --+
                                                             +--> summary.json
                       cases.csv          "did it alarm?"  --+    report.md
```

### Each file, using one case

The case is task-016 with the hidden line endings changed.

**`impact_cases.jsonl`** gets one line each time a changed copy is finished. If the run stops, the script reads this file and skips what is already done. Shortened:

```json
{"task": "task-016", "edit": "crlf_line_endings", "same_code": false,
 "official_before": "passed", "official_after": "failed",
 "passed_before": 4, "passed_after": 3, "new_failures": 1, "outcome": "new_failures"}
```

**`impact_cases.csv`** holds the same rows as a spreadsheet. It answers "did the change break anything?" Selected columns:

| task | edit | passed_before | passed_after | new_failures |
| --- | --- | --- | --- | --- |
| task-016 | crlf_line_endings | 4 | 3 | 1 |

**`cases.csv`** answers "did the alarm fire?" `True` means it fired. The `kind` column is `clean` (unchanged run), `harmless` (changed copy) or `injected` (planted error). Selected columns:

| kind | edit | task | exact_flagged | normalised_flagged |
| --- | --- | --- | --- | --- |
| harmless | crlf_line_endings | task-016 | True | False |

**`summary.json`** holds the totals over all cases, for use by other programs.

**`report.md`** holds the totals as readable tables. This is the one to quote.

For this case, the two answers together show that the exact check caught a real breakage and the normalised check missed it.

## How to read the results

### 1. `report.md`, first section

Each case falls into one of four columns:

| Column | Meaning |
| --- | --- |
| Alarm, edit broke something | correct detection |
| Alarm, nothing broke | false positive |
| Silent, edit broke something | missed |
| Silent, nothing broke | correctly ignored |

### 2. Saved numbers

| Cases | Check | Correct detection | False positive | Missed | Correctly ignored |
| --- | --- | --- | --- | --- | --- |
| Unchanged runs (164) | both | 0 | 0 | 0 | 164 |
| Harmless edits (1185) | exact | 6 | 1179 | 0 | 0 |
| Harmless edits (1185) | normalised | 3 | 489 | 3 | 690 |
| Planted errors (164) | both | 101 | 63 | 0 | 0 |

- **Unchanged runs:** false positive rate 0 of 164 for both checks.
- **Harmless edits that broke nothing:** the exact check flagged 1179 of 1179 (100%). The normalised check flagged 489 of 1179 (41.5%).
- **The trade-off:** the normalised check raises fewer false alarms but missed 3 of the 6 edits that broke something.
- **Planted errors:** all were flagged, but only 101 of 164 broke a test in the Coder's program. A changed message is not always an error.

### 3. Later sections of `report.md`

"Detail 1" breaks the alarms down by edit. It counts all 1185 edited cases as harmless, including the 6 that broke a test. "Detail 2" shows how often each edit broke a test.

### 4. One task

In `impact_cases.csv`, filter the `task` column. `passed_before` and `passed_after` count the tests passed, and `new_failure_names` lists the ones that broke.

## Limitations

- Only the Coder is rerun. The Test Engineer might repair some of the broken programs.
- Only the PM-to-Coder handoff is studied.
- The edits are a fixed list, not every possible harmless change.
- The results come from one machine. Model output can differ between machines and occasionally between runs, so a rerun may not match every number.
