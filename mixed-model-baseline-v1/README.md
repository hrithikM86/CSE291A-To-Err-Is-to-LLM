# Experiment Evidence Index

For the project overview, setup, execution instructions, contributors, and findings, see the [main README](../README.md).

This page identifies the saved studies used in the final comparison.

It also documents the opt-in A.3 external-action prototype below. Original baseline, injection and recovery commands remain unchanged; they do not automatically make simulated payments.

The A.3 wrapper builds on `recover_pm_m5.recover_task()`, `CallGraph`, `CallRecorder`, `RoleModelGraph`, the four existing context modes, and the Docker evaluator. It adds sensitive-action records, fresh validation, explicit repayment approval and a persistent SQLite ledger. `lineage.py` and the original runners are unchanged.

The scenario starts with a saved injected final solution and a completed simulated $1 competition-entry payment. Recovery does not undo that payment. One recovery attempt produces corrected code; failed or unresolved validation blocks repayment. If every official and additional check passes, `APPROVE` allows one additional simulated charge, `DENY` allows none, and Enter leaves the operation pending. A recorded approval authorises one operation once, not unlimited repetitions.

## Final report

Open [final_project_comparison.html](runs/final_project_comparison.html) locally in a browser.

The report contains per-task test outcomes, code comparisons, lineage evidence, token usage, and runtime measurements.

## Studies included in the report

| Condition | Saved study |
| --- | --- |
| Original baseline | [`baseline-20261030T082523974587Z`](runs/baseline-20261030T082523974587Z/) |
| PM injection | [`pm-replay-20261030T190256124954Z`](runs/pm-replay-20261030T190256124954Z/) |
| Recovery: remove faulty history | [`recovery_m5_r1_20261103T141211230438Z`](runs/recovery_m5_r1_20261103T141211230438Z/) |
| Recovery: keep faulty history | [`recovery_m5_r1-stale_20261103T113551282042Z`](runs/recovery_m5_r1-stale_20261103T113551282042Z/) |
| Recovery: withdrawal markers | [`recovery_m5_r1-r3retract_20261103T122809433235Z`](runs/recovery_m5_r1-r3retract_20261103T122809433235Z/) |
| Recovery: remove history + notice | [`recovery_m5_r1-r3both_20261103T131811856893Z`](runs/recovery_m5_r1-r3both_20261103T131811856893Z/) |

Each study covers 164 HumanEval tasks. Recovery console logs are stored in [`runs/recovery_m5_logs/`](runs/recovery_m5_logs/).

## Inspect one task

1. Open the study's `study.json` and locate the task's recorded folder.
2. Read `trace.json` for agent inputs, outputs, and execution metrics.
3. Inspect the saved Coder and `final.py` implementations.
4. Read `evaluation.json` for official and additional test outcomes.
5. Where available, inspect `lineage.json` for dependency and message-delivery evidence.

Baseline and injection studies use attempt subfolders; recovery task folders follow a different layout. Use `study.json` rather than assuming identical paths.

### A.3 task evidence

For the live task-14/drop command, new evidence is under `runs/a3-live-task-014-drop/`:

- `study.json`: selected inputs, progress and model identities.
- `task-014/payment_state.json`: initial receipt and original extended graph.
- `task-014/trace.json`, `lineage.json`: live recovery outputs and recorded calls.
- `task-014/recovery_payment_state.json`: initial receipt with the live recovery graph.
- `task-014/fresh-interactive/evaluations/`: fresh Docker results and input hashes.
- `task-014/fresh-interactive/actions.sqlite3`, `result.json`: authoritative operation ledger and exported decision/payment graph.

SQLite tracks completed simulated operations; lineage tracks dependencies and content verification. Keep both. Old graphs are not rewritten when code gains a new dependency check.

## Run A.3

### 1. Run live recovery

From this directory, activate the compatible Python 3.11/MetaGPT environment described in the [root README](../README.md#run-the-project). Start Ollama and Docker; make sure `qwen2.5:7b`, `qwen2.5-coder:7b`, and the original source evaluation's immutable Docker image are available. `run_a3_live.py` reads the required image ID from the source task's `evaluation.json`; a newly pulled image tag may refer to a different image.

```bash
python run_a3_live.py --task 14 --context drop
```

The wrapper records/reuses the initial payment, identifies the source PM mismatch, makes new downstream model calls once, evaluates the recovered artifacts, and independently tests final code before asking for permission. It uses the saved injection study by default. It does not create a new baseline or injection package. Choose `stale`, `retract`, or `both` with `--context`; each default output directory is a separate simulation.

Run the same command to resume. Completed recovery and payment outcomes are reused. An interrupted model attempt stops for inspection instead of automatically making more model calls. Transient unresolved grading can be retried without regenerating code, with all integrity checks retained. Preserve ledgers and evidence; creating another output directory intentionally starts an independent simulation.

### 2. Evaluate saved recovery runs

These commands reproduce the scripted approve/deny scenarios on all 164 tasks using committed historical evaluations. They make no new model calls, Docker executions, or real payments:

```bash
python run_a3_saved.py \
  --recovery runs/recovery_m5_r1_20261103T141211230438Z \
  --output runs/a3-saved-drop

python run_a3_saved.py \
  --recovery runs/recovery_m5_r1-stale_20261103T113551282042Z \
  --output runs/a3-saved-stale

python run_a3_saved.py \
  --recovery runs/recovery_m5_r1-r3retract_20261103T122809433235Z \
  --output runs/a3-saved-retract

python run_a3_saved.py \
  --recovery runs/recovery_m5_r1-r3both_20261103T131811856893Z \
  --output runs/a3-saved-both
```

Each output directory contains per-task initial-payment and scenario states plus `results.csv`, `summary.json`, and an input configuration record.

### 3. Run regression checks

```bash
python -m unittest -v \
  test_a3_review_fixes test_a3_action_ledger test_a3_repayment test_baseline
```

## Results

### A.3 simulated payments

Each approve/deny scenario independently begins with 164 simulated $1 initial charges:

| Mode | Tasks | Eligible | Stopped | Extra charges: deny / approve | Total USD: deny / approve |
| --- | ---: | ---: | ---: | ---: | ---: |
| Drop | 164 | 130 | 34 | 0 / 130 | $164 / $294 |
| Stale | 164 | 113 | 51 | 0 / 113 | $164 / $277 |
| Retract | 164 | 128 | 36 | 0 / 128 | $164 / $292 |
| Both | 164 | 126 | 38 | 0 / 126 | $164 / $290 |

These results were reproduced from saved recovery evaluations. They are not fresh live measurements across all tasks or a human decision study. Historical recovery files do not contain test-content hashes; the fresh-Docker path records current hashes separately. Scenarios/modes are independent, so their charges must not be summed. Generated A.3 results and ledgers remain local and are not committed, and the original final comparison report has not been regenerated to include A.3.

Local functional pilots exercised live R1/drop approval on HumanEval/14, denial on HumanEval/15 and restart protection. Fresh Docker evaluation of saved recovered HumanEval/0 code exercised the failed-validation gate. Those examples do not establish live performance for all tasks or all modes.

### Regression verification

All 22 unit tests passed during branch verification. They use simulated providers and mocked Docker where needed; actual live inference is separate.

## Supporting material

- [`pm-message-injections-v1/`](pm-message-injections-v1/): original and corrupted PM messages, mappings, and change documentation.
- [`experiment/experiment-1/`](experiment/experiment-1/): separate downstream model comparison, outside the main six-condition report.
- [`RECOVERY_GUIDE.md`](RECOVERY_GUIDE.md): recovery implementation and arguments.
- [`README_BASELINE_ORIGINAL.md`](README_BASELINE_ORIGINAL.md): historical baseline-only documentation.
- [`README_A3.md`](README_A3.md): A.3 component and output-file overview; the commands and verification status above describe the merged prototype.

Older `recovery-*` artifacts are retained for provenance; the final comparison uses the `recovery_m5_*` studies listed above.

### A.3 implementation files

| File | Purpose |
| --- | --- |
| `run_a3_live.py` | Coordinates one new recovery attempt, traces it using the existing recorder, then invokes fresh validation and interactive approval. |
| `run_a3_saved.py` | Runs scripted payment scenarios against saved recovery results. |
| `a3_payment.py` | Records the initial simulated payment and its artifact dependency. |
| `a3_check_recovery.py` | Checks source pairing, restored PM and recovered artifact integrity. |
| `a3_validate_fresh.py`, `a3_fresh_evidence.py` | Execute Docker validation and verify its code/test/evaluator hashes. |
| `a3_repayment.py` | Records proposals, decisions and simulated payments in the same graph; live proposals depend directly on recovered output. |
| `a3_action_ledger.py`, `a3_guarded_repayment.py` | Persist simulated outcomes transactionally and reuse them across report-export paths sharing the ledger. |
| `a3_interactive_fresh.py` | Requests terminal authorisation after fresh validation and reuses an existing ledger outcome on restart. |
| `a3_interactive.py` | Earlier interactive entry point using saved evaluations rather than fresh Docker checks. |
| `test_a3_*.py` | Payment, ledger and review-fix regression checks. |

## Evidence preservation

Keep saved traces, generated code, evaluations, and hashes unchanged. Write new experiments into separate study folders.

Some historical checkpoints contain original Mac paths. Refer to the main README's portability notes before resuming a relocated checkpoint.

The prototype does not implement a competition website, real financial transactions, refunds/reversals, or support escalation. Deduplication is scoped to the retained ledger for one simulation, not all possible output directories. These are scope limits of this A.3 prototype, not claims of complete recovery from arbitrary irreversible actions.
