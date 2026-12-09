# A.1: Detection reliability and false positives

How often does lineage trigger recovery when nothing is wrong?

The check is part of `run_pm_replay.py`. Throughout this page, **PM** means the Project Manager, whose checklist goes to the Coder.

## Flow

For each task the replay records three kinds of case:

```text
clean      saved baseline run, nothing changed          -> lineage alarm?
fault      injected PM message -> Coder -> Test Engineer -> tests -> lineage alarm?
harmless   edited PM message   -> Coder -> Test Engineer -> tests -> lineage alarm?
```

The fault case is the normal replay. The harmless cases run only with `--harmless`, and go through the same code as the fault, with a different message delivered.

An **alarm** means lineage found a changed PM message, which is what triggers recovery. Recovery itself is not run.

A test is **newly failing** if the baseline final program passed it and the new one does not.

| Case | Alarm | Newly failing tests | Outcome |
| --- | --- | --- | --- |
| clean | no | | `correct_silence` |
| clean | yes | | `false_positive` |
| fault | yes | any or none | `correct_alarm` |
| fault | no | any or none | `missed` |
| harmless | yes | none | `false_positive` |
| harmless | yes | some | `correct_alarm` |
| harmless | no | none | `correct_silence` |
| harmless | no | some | `missed` |

An alarm on an injected fault is correct because the message really was changed. The report also counts the faults after which the final program still passed everything the baseline passed.

False positive rate = cases incorrectly flagged / cases evaluated, over clean and harmless cases.

## Harmless edits

| Name | Change |
| --- | --- |
| `trailing_newline` | blank line added at the end |
| `synonym_headings` | headings reworded |
| `crlf_line_endings` | hidden line-ending characters changed |
| `strip_trailing_spaces` | spaces at the ends of lines removed |
| `collapse_blank_lines` | extra blank lines removed |
| `double_space_after_period` | two spaces after full stops |
| `bullet_marker_swap` | different bullet symbol |
| `leading_courtesy_line` | polite first line added |

`trailing_newline,synonym_headings` is the suggested pair: one change of layout and one of wording. An edit is skipped for a task if it has nothing to change.

## How to run it

Run it the same way as the replay, adding `--harmless`:

```bash
python run_pm_replay.py --baseline runs/baseline-20261030T082523974587Z --injections pm-message-injections-v1 --harmless trailing_newline,synonym_headings --limit 1
```

Use `--limit 164` for all tasks. Resume a stopped run with `--resume runs/<folder>`; the chosen edits are remembered.

The checkpoint fingerprints `false_positives.py` as well as the replay runner.
Completed harmless edits are saved incrementally and reused on resume. If grading
is unresolved, resume repeats grading without regenerating the artifact. An
interrupted model call stops for inspection; it is not silently repeated.
Existing studies made with an older fingerprint require their original code to
resume. Do not edit their saved hashes to bypass this check.

Without `--harmless` the replay does what it did before and also records the clean and fault cases.

Each harmless edit adds a Coder and a Test Engineer call per task, so two edits make the run about three times as long.

## Output

In the replay study folder:

| File | Contents |
| --- | --- |
| `false_positives.md` | totals and false positive rate; start here |
| `false_positives.csv` | one row per case |
| `task-NNN/attempt-N/alarms.json` | the cases of one task |
| `task-NNN/attempt-N/harmless-<edit>/` | messages, code, trace, lineage and tests of one edit |

Both summary files are rewritten after every task.

Columns of `false_positives.csv`: `task_id`, `kind`, `edit`, `alarm`, `tests_passed`, `tests_total`, `new_failures`, `outcome`.

The model calls made for harmless edits are not included in the replay's `calls.csv` and `totals.json`.

## Running on Windows

The replay needs Linux or macOS. On Windows it was run in Ubuntu under WSL:

- Python 3.11 with `metagpt==0.8.1` and the versions in `environment-lock.txt`.
- Docker Desktop with WSL integration switched on for Ubuntu.
- `%USERPROFILE%\.wslconfig` containing `networkingMode=mirrored` under `[wsl2]`, so that Ubuntu can reach Ollama.
- A clone made with `core.autocrlf=false`, since the replay compares file hashes.
- `--image python@sha256:b7a9e5f6a93d6d4a31f129bbd4bdee69efccb6ded0fb230d78aafaf37af98377`, the test image of the baseline.

The published MetaGPT 0.8.1 failed with the installed Ollama version on an empty `usage` field. In the installed copy of `metagpt/provider/openai_api.py`, the two `hasattr(..., "usage")` tests were changed to `getattr(..., "usage", None)`. This is not part of this repository.

## Limitations

- Only the PM-to-Coder handoff is studied.
- The harmless edits are a fixed list.
- Each case is run once, so some differences may come from model variation.
- Passing the tests does not prove a program is correct.
