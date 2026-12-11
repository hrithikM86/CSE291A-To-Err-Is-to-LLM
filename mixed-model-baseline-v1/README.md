# Experiment Evidence Index

For the project overview, setup, execution instructions, contributors, and findings, see the [main README](../README.md).

This page identifies the current endsem and archived midterm evidence, gives segment-level commands, and reports results in the report’s order. For a complete file map, see [`results_directory.md`](../results_directory.md).

It also documents the opt-in A.3 external-action prototype below. Original baseline, injection and recovery commands remain unchanged; they do not automatically make simulated payments.

The A.3 wrapper builds on `recover_pm_m5.recover_task()`, `CallGraph`, `CallRecorder`, `RoleModelGraph`, the four existing context modes, and the Docker evaluator. It adds sensitive-action records, fresh validation, explicit repayment approval and a persistent SQLite ledger. `lineage.py` and the original runners are unchanged.

The scenario starts with a saved injected final solution and a completed simulated $1 competition-entry payment. Recovery does not undo that payment. One recovery attempt produces corrected code; failed or unresolved validation blocks repayment. If every official and additional check passes, `APPROVE` allows one additional simulated charge, `DENY` allows none, and Enter leaves the operation pending. A recorded approval authorises one operation once, not unlimited repetitions.

## Final report

Open the current [endsem dashboard](runs/endsem-final-20261209/report.html) locally in a browser; its [JSON](runs/endsem-final-20261209/report.json) and CSVs preserve phase-specific denominators and failures. Qwen fully completed 164/164 tasks; DeepSeek fully completed 136/164 across all extensions (146 across the six core conditions).

The archived midterm report remains [final_project_comparison.html](runs/final_project_comparison.html).

The report contains per-task test outcomes, code comparisons, lineage evidence, token usage, and runtime measurements.

The separate [DeepSeek combined report](runs/ucsd-deepseek-midterm-8192/combined-report/report.html) covers the hosted midterm workflow. It preserves partial task evidence; the [DeepSeek results below](#deepseek-hosted-midterm-evaluation) use the same 147 fully evaluated tasks in all six conditions. Download/open either HTML locally or use VS Code Live Preview.

## Studies included in the report

The current integrated study is [`endsem-final-20261209`](runs/endsem-final-20261209/), with separate `qwen/`, `deepseek/` and `requests/` trees. Its original execution revision is `0510d2475b61a15442bf3bc06db1e9f47fc57ced`. The following table identifies the archived midterm sources, not new endsem phase folders.

| Condition | Saved study |
| --- | --- |
| Original baseline | [`baseline-20261030T082523974587Z`](runs/baseline-20261030T082523974587Z/) |
| PM injection | [`pm-replay-20261030T190256124954Z`](runs/pm-replay-20261030T190256124954Z/) |
| Recovery: remove faulty history | [`recovery_m5_r1_20261103T141211230438Z`](runs/recovery_m5_r1_20261103T141211230438Z/) |
| Recovery: keep faulty history | [`recovery_m5_r1-stale_20261103T113551282042Z`](runs/recovery_m5_r1-stale_20261103T113551282042Z/) |
| Recovery: withdrawal markers | [`recovery_m5_r1-r3retract_20261103T122809433235Z`](runs/recovery_m5_r1-r3retract_20261103T122809433235Z/) |
| Recovery: remove history + notice | [`recovery_m5_r1-r3both_20261103T131811856893Z`](runs/recovery_m5_r1-r3both_20261103T131811856893Z/) |

Each study covers 164 HumanEval tasks. Recovery console logs are stored in [`runs/recovery_m5_logs/`](runs/recovery_m5_logs/).

### Hosted DeepSeek evidence

| Location | Evidence |
| --- | --- |
| [`ucsd-api/`](ucsd-api/) | Hosted inference, continuation and reporting entry points. |
| [`runs/ucsd-deepseek-midterm/`](runs/ucsd-deepseek-midterm/) | Original hosted study, API journal, completed/partial tasks and generation-failure records. |
| [`runs/ucsd-deepseek-midterm-8192/`](runs/ucsd-deepseek-midterm-8192/) | Separately recorded task-completion study with its own settings, journal and evidence. |
| [`combined-report/report.html`](runs/ucsd-deepseek-midterm-8192/combined-report/report.html) | Standalone combined dashboard, including available partial task results. |
| [`combined-report/report.json`](runs/ucsd-deepseek-midterm-8192/combined-report/report.json), [`results.csv`](runs/ucsd-deepseek-midterm-8192/combined-report/results.csv), [`usage.csv`](runs/ucsd-deepseek-midterm-8192/combined-report/usage.csv) | Structured correctness, usage and timing summaries. |
| [`combined-report/adaptive_budget_sources.json`](runs/ucsd-deepseek-midterm-8192/combined-report/adaptive_budget_sources.json) | Per-task study selection and separate study cost accounting. |

In each hosted study, `study.json` tracks progress and evidence hashes; `api_journal.json` stores actual responses and usage. Task folders contain baseline/injection attempts, intervention manifests and `recovery-{mode}` outputs. `generation_failures.json` lists failures separately from executed Docker check results. Credentials are supplied through environment variables and are not part of saved role model settings.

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

For unattended experiments, use `--decision approve` or `--decision deny`:

```bash
python run_a3_live.py --task 14 --context drop --decision approve \
  --output runs/a3-memory-autoapprove-014-drop
```

This records `simulated_experiment_authorization`, not a human decision. The option does not bypass fresh validation or overwrite an existing ledger decision. Without it, the terminal prompt remains the default. The directory above contains the completed automatic-approval pilot; rerunning it reuses that outcome.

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

## Run benchmarks

### 1. Recovery regressions with baseline context

```bash
python benchmark_recovery_regression.py
```

The script compares saved reviewed final artifacts from baseline, injection and the four recovery modes. It selects passing-after-injection tasks, counts those failing after recovery, and splits them into baseline-failed and baseline-passed groups. It writes a summary, a comparison table and task-level evidence under `runs/benchmarks/`, without model calls, Docker tests or changes to historical studies. Missing/unresolved evidence is excluded.

### 2. Memory: tracer comparison and monitored live execution

```bash
# Controlled saved-artifact replay; no inference or Docker tests.
python benchmark_tracer_memory.py --task 14 --trials 3

# Sample process memory during a new live recovery simulation.
python -m pip install psutil
python benchmark_end_to_end_memory.py --ollama --docker -- \
  python run_a3_live.py --task 14 --context drop --decision approve \
    --output runs/a3-memory-new-pilot-014-drop
```

The tracer report compares no tracking, tracking, and tracking with A.3 saved-evidence processing. Retained/peak values measure Python allocations; stage changes help attribute bookkeeping, not an agent's model memory. A.3 includes validation/decision/ledger processing rather than pure graph allocation. Shared strings may be referenced without copying their contents. No tracer numbers are reported until a run is collected.

The live monitor saves `summary.json`, `samples.csv` and `docker_samples.json`. It samples workflow-tree RSS, observed Ollama RSS and their simultaneous sum, with Docker containers reported separately. Shared pages can be counted more than once, unrelated Ollama processes can affect measurements, and short peaks/containers may be missed. GPU/Metal memory is not comprehensively covered. Component maxima occur at different times and must not be added. Keep the sampling interval and model-loading conditions with the report.

Choose a new output only for an intentional new simulation; existing completed outputs skip model calls and therefore measure resume behavior. Current pilots measure A.3 recovery with reused upstream evidence, not a fresh full baseline/injection/recovery sequence. Five-agent tracer overhead may be small, but this comparison provides a basis for studying larger workflows.

## Run the hosted DeepSeek evaluation

Activate the existing Python 3.11/MetaGPT environment and start Docker. Inference uses UCSD TritonAI, so Ollama is not required. From this directory, configure credentials privately in macOS zsh and enter the API folder:

```bash
export OPENAI_BASE_URL="https://tritonai-api.ucsd.edu/v1"
read -s "OPENAI_API_KEY?Paste your UCSD API key: "
echo
export OPENAI_API_KEY
cd ucsd-api
```

All five roles use `api-deepseek-4.1-flash`. The pipeline reuses the midterm data, prompts, tests, dependency recorder and four context modes. Injection keeps the corrupted PM text byte-identical, pairs it with a fresh hosted baseline, and recovery restores that baseline's verified PM message. No A.3 payments or later benchmark additions are executed.

### 1. Start or resume a new study

```bash
python continue_ucsd_midterm_v2.py \
  --output ../runs/ucsd-deepseek-new-midterm --max-tasks 1

caffeinate -i python continue_ucsd_midterm_v2.py \
  --output ../runs/ucsd-deepseek-new-midterm
```

The complete midterm workflow plans 15 generation calls per task: five baseline, two injection, and two for each recovery mode. Calls can be blocked by generation failures; later task-completion runs incur additional requests. Completed phases are hash-verified, and exact saved API responses are reused to reconstruct interrupted phases. Empty output is recorded as a generation failure with subsequent dependent conditions blocked; nonempty truncated output is evaluated as returned. Uncertain requests are not silently retried. This is application-level checkpointing, not provider-side idempotency.

### 2. Complete unfinished tasks in a separate study

After the source study finishes processing, its incomplete tasks can be run through the existing completion entry point:

```bash
python run_ucsd_adaptive_budget.py \
  --source ../runs/ucsd-deepseek-new-midterm \
  --output ../runs/ucsd-deepseek-new-completion --max-tasks 1
```

Remove `--max-tasks 1` to continue. Each selected task is rerun from baseline to keep its downstream dependencies consistent. The combined report selects one study per task. Fresh commands are billable; they do not merely reopen the published result. Keep source/output directories distinct, code and inputs unchanged, and preserve journals and policy files when resuming.

### 3. View saved results without rerunning inference

```bash
open ../runs/ucsd-deepseek-midterm-8192/combined-report/report.html
```

This HTML is standalone. Its companion files and study provenance are linked above. Archived checkpoints contain original Mac paths; opening evidence works independently of whether a relocated checkpoint can be resumed. Do not rewrite original paths/hashes to force a resume.

## Run the integrated endsem evaluation

The integrated [endsem launcher](endsem/run_endsem.py) runs the same implemented segments for both providers. All commands below run from `mixed-model-baseline-v1/`. Use Python 3.11 with the recorded MetaGPT environment, `psutil`, both Ollama models, Docker Desktop and the exact evaluation image ID. Hosted calls additionally require `OPENAI_BASE_URL=https://tritonai-api.ucsd.edu/v1` and `OPENAI_API_KEY` in the environment; never put the key in source control.

```bash
python -m pip install psutil

# A new two-task pilot, then the entire schedule in that same new folder.
python -u endsem/run_endsem.py pilot \
  --output runs/endsem-new-study --api-budget-usd 10

# Start only after PILOT READY: True. Repeat this command to resume.
caffeinate -i python -u endsem/run_endsem.py run \
  --output runs/endsem-new-study

# Read-only with respect to model inference / Docker: rebuild the saved dashboard.
python endsem/run_endsem.py report --output runs/endsem-final-20261209
open runs/endsem-final-20261209/report.html
```

The USD 10 example is a known-estimated-spend stopping threshold, not a hard billing cap or full-run cost promise. The default schedule allows up to 17,056 model requests across both models; completed pilots are reused. The 164-task extension cohort, eight A.1 edits, three allocation trials and three role repeats are frozen before execution. Generation failures are terminal recorded outcomes, dependent phases are blocked, and uncertain API outcomes require explicit retry authorization. Completed records are verified before reuse. Use a separate folder for a changed plan; do not regenerate archived results just to view them.

For individual segments, the existing entry points remain available:

| Segment | Brief command / scope |
| --- | --- |
| Five-agent baseline | `python run_baseline.py --start 0 --limit 1` (Qwen pilot; use `--limit 164` for all tasks). |
| Original paired PM injection | `python run_pm_replay.py --baseline runs/baseline-20261030T082523974587Z --injections pm-message-injections-v1 --start 0 --limit 1` (this explicit pair is historical; the integrated runner prepares a new paired manifest). |
| A.1 harmless edits | Add `--harmless all` to that replay command; inspect `alarms.json` and the resulting false-positive report. |
| R1 and simulated-history R3 | `python recover_pm_m5.py --tasks 14 --method r1 --context drop --oracle-source lineage`; choose `stale`, `retract` or `both`. |
| A.4 persistent role memory | `python memory_recovery.py --tasks 14`; use `--set every` for all tasks. The standalone runner uses Ollama; the integrated endsem adapter supports DeepSeek too. |
| A.3 fresh guarded payment | `python run_a3_live.py --task 14 --context drop --decision approve`; choose `deny` or omit `--decision` for interactive authorization. All payments are simulated. |
| A.3 historical saved evidence | `python run_a3_saved.py --recovery runs/recovery_m5_r1_20261103T141211230438Z --output runs/a3-saved-new-drop` (no inference or Docker). |
| Historical regression analysis | `python benchmark_recovery_regression.py` (reads archived midterm studies). New endsem regressions are already in its `regressions.csv`. |
| Tracer allocations | `python benchmark_tracer_memory.py --task 14 --trials 3` (saved artifacts, no inference). To analyze endsem, pass `--source runs/endsem-final-20261209/qwen/task-014/injection --recovery runs/endsem-final-20261209/qwen/task-014/drop`. |
| Monitored live memory | `python benchmark_end_to_end_memory.py --ollama --docker -- python run_a3_live.py --task 14 --context drop --decision approve --output runs/a3-new-memory-pilot` (new live simulation). |
| Graph/detection component measurements | `python benchmark_micro.py offline --output runs/benchmarks/new-offline` (archived real artifacts; no model calls). |
| Standalone tracker/restart/repeatability | `python benchmark_micro.py live --quick --output runs/benchmarks/new-live`, then `python benchmark_micro.py grade runs/benchmarks/new-live` (Ollama inference and Docker grading). Name `tracker`, `savings` or `determinism` in place of `live` to select one benchmark. |
| Earlier hosted DeepSeek workflow | From `ucsd-api/`: `python continue_ucsd_midterm_v2.py --output ../runs/ucsd-new-study --max-tasks 1`; see the existing hosted section for continuation. This older workflow does not include A.3/A.4 or the integrated benchmarks. |

The integrated launcher exposes `pilot`, `run` and `report`, not arbitrary single-phase flags. Its report command summarizes the recorded endsem run without new model calls; standalone benchmark defaults point to older studies unless explicit source options are supplied. Full checkpoint, credentials and spending instructions are in [endsem/README.md](endsem/README.md). The [results directory](../results_directory.md) maps every output to its source evidence.

## Results

### Endsem evaluation: recorded December 9–10, 2026

The new study is [`runs/endsem-final-20261209/`](runs/endsem-final-20261209/): [HTML dashboard](runs/endsem-final-20261209/report.html), [structured results](runs/endsem-final-20261209/report.json), and [file map](../results_directory.md). It follows the report’s order: fault propagation and recovery, regressions, persistent memory, detection reliability, irreversible actions, usage, restart cost, and tracking overhead. Numbers below are aggregated from its committed `report.json`, `plan.json`, phase records and tracer trials, not from unfilled tables in the endterm report draft. The archived midterm results remain separately identified below.

Both deployments use the same 164 HumanEval tasks, official suite, 504 additional checks and byte-identical task-specific PM faults. Each fresh baseline is paired with those fault bytes. R1 restores the faulty run’s own hash-verified pre-delivery PM output; a clean baseline is comparison evidence, not the recovery source. Qwen assigns `qwen2.5-coder:7b` to Coder and `qwen2.5:7b` to the other roles, with temperature 0 and a 2,048-token output limit. DeepSeek assigns `api-deepseek-4.1-flash` to all five roles with a fixed 8,192-token limit, including reasoning. Model assignment and budget both change, so this is not a single-variable comparison. Earlier single-request probes at 16,384 and 81,920 tokens still returned no visible output for a persistently failing request; they did not establish a dataset-wide benefit. This new run keeps 8,192 fixed rather than escalating budgets mid-study. Those earlier probe costs are not part of the endsem totals.

The frozen plan selects all 164 tasks for persistent memory, full restart and repeatability as well as the core study. It schedules eight harmless edits, three isolated allocation trials per task/control, and three identical-input repeats per downstream role. The recorded machine is macOS 27.2.1, arm64, 10 CPUs, Python 3.11.17; the project setup uses an Apple M5 Mac with 16 GB RAM. Model/package identities, Docker image ID and source hashes are in `plan.json`.

| Deployment | Completed / planned phases | Generation-failed | Blocked | Fully completed tasks |
| --- | --- | --- | --- | --- |
| Qwen | 5084/5084 | 0 | 0 | 164/164 |
| DeepSeek | 4610/5084 | 43 | 431 | 136/164 |

The launcher finished processing with no running, unstarted or infrastructure-error phases. **Completed does not mean passed.** DeepSeek has 146 tasks with all six core conditions completed, but only 136 with every scheduled extension completed. The tables below retain available phase-specific evaluations rather than discarding partial tasks. All 43 DeepSeek generation-failed phases exhausted the output limit with no visible generated output; 431 dependent phases were blocked rather than scored as test failures.

**DeepSeek endsem budget: 8,192 tokens/request; 136/164 tasks fully completed across the entire schedule.** The older adaptive-budget DeepSeek study below has a different 147-task matched cohort and must not be combined with this run.

#### Fault propagation and selective recovery

Pass means the official suite and every additional check pass. The Test Engineer returns reviewed code; Docker is the separate evaluator. Every fraction below states its evaluated denominator; unavailable tasks are not passes or executed-test failures. Recovery eligibility is baseline-final passing followed by injection-final failing. $\mathrm{PassRate}=N_{\mathrm{passing}}/N_{\mathrm{evaluated}}$ and $\mathrm{RecoveryRate}=N_{\mathrm{recovered}}/N_{\mathrm{eligible,\ evaluated}}$; an empty eligible cohort gives N/A.

**Qwen**

| Condition | Output | Evaluated / planned | Official passed | Additional passed | All checks passed | Recovered / eligible |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | Coder | 164/164 | 128/164 | 458/504 | 124/164 | — |
| baseline | Tester | 164/164 | 133/164 | 466/504 | 130/164 | — |
| injection | Coder | 164/164 | 54/164 | 325/504 | 47/164 | — |
| injection | Tester | 164/164 | 118/164 | 437/504 | 114/164 | — |
| drop | Coder | 164/164 | 128/164 | 458/504 | 124/164 | — |
| drop | Tester | 164/164 | 133/164 | 466/504 | 130/164 | 27/27 (27 evaluated) |
| stale | Coder | 164/164 | 80/164 | 379/504 | 75/164 | — |
| stale | Tester | 164/164 | 119/164 | 443/504 | 113/164 | 7/27 (27 evaluated) |
| retract | Coder | 164/164 | 128/164 | 462/504 | 124/164 | — |
| retract | Tester | 164/164 | 131/164 | 464/504 | 128/164 | 27/27 (27 evaluated) |
| both | Coder | 164/164 | 127/164 | 457/504 | 123/164 | — |
| both | Tester | 164/164 | 129/164 | 459/504 | 126/164 | 25/27 (27 evaluated) |

**DeepSeek**

| Condition | Output | Evaluated / planned | Official passed | Additional passed | All checks passed | Recovered / eligible |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | Coder | 159/164 | 157/159 | 487/489 | 156/159 | — |
| baseline | Tester | 151/164 | 151/151 | 465/465 | 151/151 | — |
| injection | Coder | 150/164 | 128/150 | 430/462 | 122/150 | — |
| injection | Tester | 149/164 | 149/149 | 458/458 | 149/149 | — |
| drop | Coder | 149/164 | 148/149 | 456/458 | 147/149 | — |
| drop | Tester | 148/164 | 148/148 | 455/455 | 148/148 | N/A: no eligible tasks |
| stale | Coder | 149/164 | 148/149 | 456/458 | 147/149 | — |
| stale | Tester | 147/164 | 147/147 | 452/452 | 147/147 | N/A: no eligible tasks |
| retract | Coder | 149/164 | 149/149 | 457/458 | 148/149 | — |
| retract | Tester | 149/164 | 148/149 | 457/458 | 148/149 | N/A: no eligible tasks |
| both | Coder | 149/164 | 149/149 | 457/458 | 148/149 | — |
| both | Tester | 149/164 | 149/149 | 458/458 | 149/149 | N/A: no eligible tasks |

Qwen injection reduces Coder all-pass outcomes from 124 to 47; review brings the injected final output to 114. Drop restores the baseline total of 130 and recovers 27/27 injection-broken tasks; Stale recovers 7/27. DeepSeek has no evaluated baseline-passing final task that fails after injection in this new run, so its recovery-success rate is **N/A**, not 100%. Different evaluated cohorts and reasoning budgets limit cross-model comparisons.

#### Recovery regressions with baseline context

Among injection-final-passing tasks with resolved baseline and recovery evidence, $\mathrm{RegressionRate}=N_{\mathrm{injection\ pass,\ recovery\ fail}}/N_{\mathrm{eligible,\ evaluated}}$. Classify each regression by baseline outcome; matching failure status does not establish the same underlying bug.

| Deployment | Mode | Evaluated eligible | Regressed | Rate | Baseline failed | Baseline passed |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen | drop | 114 | 11 | 9.65% | 11 | 0 |
| Qwen | stale | 114 | 8 | 7.02% | 1 | 7 |
| Qwen | retract | 114 | 13 | 11.40% | 11 | 2 |
| Qwen | both | 114 | 13 | 11.40% | 11 | 2 |
| DeepSeek | drop | 148 | 0 | 0.00% | 0 | 0 |
| DeepSeek | stale | 147 | 0 | 0.00% | 0 | 0 |
| DeepSeek | retract | 149 | 1 | 0.67% | 0 | 1 |
| DeepSeek | both | 149 | 0 | 0.00% | 0 | 0 |

DeepSeek Retract regresses HumanEval/103, which passed in both earlier conditions. Task lists are in `regressions.csv` and `report.json`; Qwen’s lists agree with the archived regression analysis.

#### History cleaning with persistent role memory (A.4)

The Coder and Test Engineer first build real MetaGPT role memory on the corrupted checklist. Each cleaning mode starts from copies of those same memories. Exact request lists are checked for full invalidated artifacts and injection-rule fragments.

| Deployment | Mode | Final all-pass / evaluated | Payloads with full faulty artifact / checked | Rule-fragment occurrences |
| --- | --- | --- | --- | --- |
| Qwen | drop | 130/164 | 0/328 | 0 |
| Qwen | stale | 119/164 | 317/328 | 444 |
| Qwen | retract | 130/164 | 0/328 | 0 |
| Qwen | both | 129/164 | 0/328 | 0 |
| DeepSeek | drop | 148/148 | 0/296 | 39 |
| DeepSeek | stale | 148/148 | 280/296 | 1688 |
| DeepSeek | retract | 147/147 | 0/294 | 39 |
| DeepSeek | both | 144/144 | 0/288 | 38 |

All recorded recovery-memory trace statuses are `completed`. Stale retains faulty memory deliberately. The three cleaning modes remove detected full faulty artifacts, but DeepSeek still has some rule-fragment matches after cleaning. Those lexical matches can overlap valid content and are not proof of semantic influence. Conversely, no exact match does not rule out paraphrased influence. The legacy 4,096-token context-risk flag is an Ollama heuristic, not a verified DeepSeek limit.

#### Detection reliability and harmless edits (A.1)

Lineage detects a changed message, not whether that change is wrong. The endsem run evaluates all eight implemented edits, unlike the two-edit subset quoted in the draft report. Some transformations leave a task’s text unchanged. For test-stable clean/harmless controls, $\mathrm{FPR}=\mathrm{FP}/(\mathrm{FP}+\mathrm{TN})$.

| Deployment | Case | Evaluated | Alarms | Cases with newly failing checks | FPR on test-stable controls |
| --- | --- | --- | --- | --- | --- |
| Qwen | clean | 164 | 0 | 0 | 0/164 (0.00%) |
| Qwen | fault | 164 | 164 | 32 | N/A |
| Qwen | harmless | 1312 | 1185 | 8 | 1177/1304 (90.26%) |
| DeepSeek | clean | 151 | 0 | 0 | 0/151 (0.00%) |
| DeepSeek | fault | 149 | 149 | 0 | N/A |
| DeepSeek | harmless | 1199 | 1028 | 0 | 1028/1199 (85.74%) |

On completed injection phases, the recorded top suspect is Project Manager in 164/164 Qwen and 149/149 DeepSeek tasks. Harmless cases are not independent evidence of semantic errors: Qwen has eight cases introducing newly failing checks, while 1,177 test-stable edits raise false alarms. `a1.csv` records each task/edit separately.

#### Irreversible actions and guarded repayment (A.3)

An initial simulated $1 payment survives upstream invalidation. Fresh Docker validation of recovered final code gates a second proposal, which links directly to the recovered Test Engineer output in lineage. Approve and deny branch from the same recovered artifact into independent ledgers. A second export from each ledger exercises persistent duplicate protection.

| Deployment | Mode | Evaluated tasks | Eligible | Validation-blocked | Extra payments: approve | Extra payments: deny | Restart checks passed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | drop | 164 | 130 | 34 | 130 | 0 | 328/328 |
| Qwen | stale | 164 | 113 | 51 | 113 | 0 | 328/328 |
| Qwen | retract | 164 | 128 | 36 | 128 | 0 | 328/328 |
| Qwen | both | 164 | 126 | 38 | 126 | 0 | 328/328 |
| DeepSeek | drop | 148 | 148 | 0 | 148 | 0 | 296/296 |
| DeepSeek | stale | 147 | 147 | 0 | 147 | 0 | 294/294 |
| DeepSeek | retract | 149 | 148 | 1 | 148 | 0 | 298/298 |
| DeepSeek | both | 149 | 149 | 0 | 149 | 0 | 298/298 |

All 2,498 recorded scenario restart checks pass; every deny scenario records zero additional payments. Qwen exercises failed-validation blocking in every mode; DeepSeek Retract has one validation-blocked case. Generation-blocked phases do not enter the A.3 evaluated denominator. These are simulated authorizations and charges, not real payments, human decisions, or API spending. Do not sum independent scenarios into a financial total.

#### Token usage, request time, throughput and API cost

$N_{\mathrm{tok}}=N_{\mathrm{input}}+N_{\mathrm{output}}$, $T=\sum_j t_j$, and $Q=N_{\mathrm{tok}}/T$. Request time includes provider/network time, excludes Docker grading and is not total experiment elapsed time. Rows include attempted calls with usage, including unsuccessful generation; reused upstream calls are not charged again.

| Deployment | Condition | Requests | Input tokens | Output tokens | Request seconds | Tokens/s |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen | baseline | 820 | 385,256 | 174,395 | 10,686.34 | 52.37 |
| Qwen | injection | 328 | 166,043 | 40,958 | 3,256.67 | 63.56 |
| Qwen | drop | 328 | 195,227 | 42,742 | 3,363.08 | 70.76 |
| Qwen | stale | 328 | 328,048 | 41,936 | 3,761.56 | 98.36 |
| Qwen | retract | 328 | 221,382 | 42,743 | 3,486.12 | 75.76 |
| Qwen | both | 328 | 211,219 | 46,612 | 3,668.58 | 70.28 |
| DeepSeek | baseline | 811 | 387,333 | 517,948 | 2,050.48 | 441.50 |
| DeepSeek | injection | 301 | 156,911 | 278,728 | 1,092.34 | 398.81 |
| DeepSeek | drop | 298 | 159,862 | 126,381 | 514.10 | 556.78 |
| DeepSeek | stale | 298 | 271,446 | 192,225 | 791.23 | 586.01 |
| DeepSeek | retract | 298 | 185,423 | 129,756 | 530.17 | 594.49 |
| DeepSeek | both | 298 | 173,593 | 126,371 | 519.23 | 577.71 |

All extensions, harmless edits, memory experiments, restarts and repeatability requests are included in the following whole-study accounting, not just the six conditions above:

| Deployment | Requests | Input tokens | Output tokens | Total tokens | Request seconds | Tokens/s | Known estimated API USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | 8,528 | 5,196,955 | 1,252,047 | 6,449,002 | 92,940.99 | 69.39 | Local compute; no token API fee |
| DeepSeek | 7,900 | 4,461,008 | 4,086,213 | 8,547,221 | 16,513.68 | 517.58 | $4.179912 |

For DeepSeek, $\widehat C=(0.25N_{\mathrm{input}}+0.75N_{\mathrm{output}})/10^6$ at the listed USD per-million-token rates. Reasoning tokens are included in completion usage once. All 7,900 hosted requests report usage; 43 finish at the token limit, and none remain uncertain. The generic JSON cost field also applies these rates to Qwen tokens; it is **not** Qwen expenditure. The historical $1.662757 hosted-study estimate belongs to separate runs. Prices, caching discounts and actual invoices may differ from standard-rate estimates.

#### Selective recovery versus measured full restart

| Deployment | Method | Matched tasks | Requests | Total tokens | Request seconds | Final all-pass | Est. API USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | full-restart | 164 | 820 | 559,651 | 10,864.05 | 130/164 | — |
| Qwen | drop | 164 | 328 | 237,969 | 3,363.08 | 130/164 | — |
| DeepSeek | full-restart | 147 | 735 | 681,947 | 1,418.31 | 147/147 | $0.337595 |
| DeepSeek | drop | 147 | 294 | 274,429 | 485.58 | 147/147 | $0.127125 |

The matched comparison reduces calls by 60% for both models. Token and time savings must be computed independently; this does not imply the same saving in elapsed wall time.

For the same matched tasks, $S_X=100(1-\sum_i X_{\mathrm{recovery},i}/\sum_i X_{\mathrm{restart},i})$ gives:

| Deployment | Request-count saving | Token saving | Request-time saving |
| --- | --- | --- | --- |
| Qwen | 60.00% | 57.48% | 69.04% |
| DeepSeek | 60.00% | 59.76% | 65.76% |

`report.json` → `savings` retains both sides per task; the original standalone `benchmark_micro.py` also supports wall-time comparisons.

#### Macro memory measurements

| Deployment | Monitored phases | Workflow peak MiB | Ollama peak MiB | Simultaneous peak MiB | Docker peak |
| --- | --- | --- | --- | --- | --- |
| Qwen | 5084 | 555.14 | 5,219.03 | 5,367.64 | Unavailable: no positive observation |
| DeepSeek | 4653 | 906.19 | Unavailable | 906.19 | Unavailable: no positive observation |

$M_{\mathrm{peak}}=\max_{t\in\mathcal T}M(t)$ over observed sampling times. These are maxima over sampled phase peaks, not sums of component maxima. RSS includes launcher bookkeeping and cached responses and can double-count shared pages. Hosted-server/GPU RAM is unmeasured. Some saved Docker summaries contain zero, but no positive evaluator-memory peak was observed; zero is not evidence that grading used no memory. Docker executed tests, while its resource measurement remains unavailable. Sampling and model-loading state limit comparisons.

#### Microbenchmarks: tracer allocations and stage contributions

Each task replays the saved Drop workflow in three isolated trials for each control. The values below are medians across task-level trial medians. This is Python allocation replay, not live process RAM, GPU/model memory, or all four context modes. Small five-agent graphs limit scalability claims. Extra retained values are medians of within-task differences and need not equal the difference between the two displayed aggregate medians.

| Deployment | Control | Tasks | Retained KiB | Peak KiB | Extra retained vs untracked KiB |
| --- | --- | --- | --- | --- | --- |
| Qwen | without_tracking | 164 | 38.98 | 38.98 | 0.00 |
| Qwen | tracer | 164 | 60.95 | 65.77 | 21.99 |
| Qwen | tracer_with_a3 | 164 | 136.39 | 300.56 | 98.35 |
| DeepSeek | without_tracking | 148 | 41.41 | 41.41 | 0.00 |
| DeepSeek | tracer | 148 | 63.46 | 68.05 | 22.08 |
| DeepSeek | tracer_with_a3 | 148 | 139.89 | 332.23 | 98.49 |

| Deployment | Stage | Tracer stage change KiB | Tracer + A.3 stage change KiB |
| --- | --- | --- | --- |
| Qwen | workflow_data | 0.00 | 0.00 |
| Qwen | shared_graph_setup | 6.69 | 6.69 |
| Qwen | product_manager | 2.87 | 2.87 |
| Qwen | architect | 3.02 | 3.02 |
| Qwen | project_manager | 3.56 | 3.56 |
| Qwen | coder | 3.05 | 3.05 |
| Qwen | test_engineer | 3.22 | 3.22 |
| Qwen | a3_initial_payment | -0.18 | 5.61 |
| Qwen | a3_validation_decision_and_ledger | -0.18 | 70.55 |
| DeepSeek | workflow_data | 0.00 | 0.00 |
| DeepSeek | shared_graph_setup | 6.78 | 6.78 |
| DeepSeek | product_manager | 2.87 | 2.87 |
| DeepSeek | architect | 3.02 | 3.02 |
| DeepSeek | project_manager | 3.56 | 3.56 |
| DeepSeek | coder | 3.05 | 3.05 |
| DeepSeek | test_engineer | 3.22 | 3.22 |
| DeepSeek | a3_initial_payment | -0.18 | 5.62 |
| DeepSeek | a3_validation_decision_and_ledger | -0.18 | 70.56 |

Extra retained allocation is $\Delta M=\widetilde M_{\mathrm{tracked}}-\widetilde M_{\mathrm{untracked}}$; each stage increment is $\delta M_s=\Delta M_s-\Delta M_{s-1}$. Shared strings are not charged exclusively to an agent; negative changes indicate released temporary allocations. A.3 includes receipts, graph serialization, validation-evidence processing and ledger handling; native SQLite allocations are not fully captured.

#### Microbenchmarks: graph operations and helper time

| Deployment | Graph phases | Load µs | Affected µs | Suspects µs | Instrumented phases | Total helper s | Median helper ms/phase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | 4264 | 4.01 | 4.27 | 2.24 | 2460 | 2.32 | 0.48 |
| DeepSeek | 3869 | 3.05 | 3.17 | 1.79 | 2216 | 0.42 | 0.20 |

Graph sizes across measured phases remain small:

| Deployment | Nodes (range) | Edges (range) | Model-call nodes (range) | PM-affected nodes (range) |
| --- | --- | --- | --- | --- |
| Qwen | 16–21 | 19–40 | 5–9 | 2–7 |
| DeepSeek | 16–21 | 19–40 | 5–9 | 2–7 |

For each operation, $\widehat t_f=\operatorname{median}_r(\Delta t_r/n_r)$, with $n_r$ executions in timed batch $r$. The table then takes medians across phases. Graph loading here reconstructs an already-decoded in-memory graph; it excludes disk I/O. Instrumented helper time excludes nested double-counting, but is not a causal estimate of end-to-end tracing slowdown and is reported per phase, not per model call. The original standalone poison-scan latency benchmark has no aggregate in this endsem report; no value is inferred from other timings.

#### Microbenchmarks: identical-input agent repeatability

| Deployment | Role | Task groups | Evaluated repeats | Identical text across repeats | Identical AST across repeats | Passing repeats | Median distinct texts / ASTs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen | coder | 164 | 492 | 164/164 | 164/164 | 372/492 | 1 / 1 |
| Qwen | test_engineer | 164 | 492 | 163/164 | 164/164 | 390/492 | 1 / 1 |
| DeepSeek | coder | 148 | 444 | 77/148 | 99/148 | 439/444 | 1 / 1 |
| DeepSeek | test_engineer | 148 | 444 | 119/148 | 135/148 | 444/444 | 1 / 1 |

$\mathrm{RepeatPassRate}=N_{\mathrm{passing\ repeats}}/N_{\mathrm{evaluated\ repeats}}$. Each completed group has three identical-input repetitions. Temperature 0 does not guarantee identical text: DeepSeek varies more often, even where reviewed code still passes. AST normalization ignores formatting, not semantic differences. Distinct AST counts can include an unparsable-output category; inspect saved candidate code before interpreting that category as a valid program structure.

#### Discussion, limitations and remaining work

Hash mismatches localise altered messages, not faults generated internally without a delivery change. Exact substring poison checks can miss paraphrases and can flag valid overlaps. Available tests do not prove correctness for every input. The two deployments differ in models, token budgets, loading conditions and evaluated cohorts; the hosted alias does not pin immutable weights, and these single-run observations are not a universal ranking. Simulated payments have no real provider/refund path. The two-provider endsem plan remains the linear PM-fault schedule. Six separately merged Qwen cyclic/revision-code-fault studies are now described in the [main README](../README.md#cyclic-workflow-results-six-separate-qwen-studies) and [results directory](../results_directory.md#4-merged-cyclic-workflow-studies); they do not alter this endsem table or dashboard. Repeated memory trials, reliable Docker memory and additional workflow/fault locations remain future evaluation.

The frozen pilot passed and the recorded offline test suite passed 46 tests with mocked services. Live evidence is separate. No new model calls or Docker evaluations are needed to reproduce these documentation tables. Do not edit archived hashes or source files to resume a pinned run after code changes; preserve its recorded revision and environment.

### Archived A.3 simulated payments

Each approve/deny scenario independently begins with 164 simulated $1 initial charges:

| Mode | Tasks | Eligible | Stopped | Extra charges: deny / approve | Total USD: deny / approve |
| --- | ---: | ---: | ---: | ---: | ---: |
| Drop | 164 | 130 | 34 | 0 / 130 | $164 / $294 |
| Stale | 164 | 113 | 51 | 0 / 113 | $164 / $277 |
| Retract | 164 | 128 | 36 | 0 / 128 | $164 / $292 |
| Both | 164 | 126 | 38 | 0 / 126 | $164 / $290 |

These results were reproduced from saved recovery evaluations. They are not fresh live measurements across all tasks or a human decision study. Historical recovery files do not contain test-content hashes; the fresh-Docker path records current hashes separately. Scenarios/modes are independent, so their charges must not be summed. These early A.3 scenario folders were local evidence; fresh endsem A.3 states and ledgers are now committed separately. The original midterm comparison report remains unchanged.

Local functional pilots exercised live R1/drop approval on HumanEval/14, denial on HumanEval/15 and restart protection. Fresh Docker evaluation of saved recovered HumanEval/0 code exercised the failed-validation gate. Those examples do not establish live performance for all tasks or all modes.

### Recovery regressions classified by baseline outcome

Reference cohort: reviewed final code that passed after PM injection. Passing means the official suite and every additional check passed.

| Mode | Evaluated eligible | Passing → failing after recovery | Regression rate | Also failed in baseline | Passed in baseline | Excluded eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Drop | 114 | 11 | 9.65% | 11 | 0 | 0 |
| Stale | 114 | 8 | 7.02% | 1 | 7 | 0 |
| Retract | 114 | 13 | 11.40% | 11 | 2 | 0 |
| Both | 114 | 13 | 11.40% | 11 | 2 | 0 |

The denominator is 114, not all 164 tasks or all 130 baseline-passing tasks. Baseline-failed regressions represent losses of injection-era improvements; baseline-passed regressions fail despite passing both earlier conditions. Neither classification proves the same underlying bug returned.

Task IDs below omit the `HumanEval/` prefix:

| Mode | Baseline failed → injection passed → recovery failed | Baseline passed → injection passed → recovery failed |
| --- | --- | --- |
| Drop | 17, 64, 99, 103, 106, 118, 122, 134, 137, 140, 159 | None |
| Stale | 64 | 12, 22, 44, 81, 86, 108, 151 |
| Retract | 17, 64, 99, 103, 106, 118, 122, 134, 137, 140, 159 | 33, 81 |
| Both | 17, 64, 99, 103, 106, 118, 122, 134, 137, 140, 159 | 12, 33 |

Local output: `runs/benchmarks/regression-baseline-context-20261205T091226631232Z/`. Its `per_task.csv` includes failed-check sets for inspection. Results use historical evaluations, which lack recovery test-content hashes. The corresponding endsem regression CSV and task evidence are now committed separately.

### Memory: HumanEval/14, R1/drop live pilots

| Sampled peak RSS | Interactive approval | Simulated automatic approval |
| --- | ---: | ---: |
| Workflow process tree | 343.98 MiB | 355.88 MiB |
| Ollama process tree | 4727.62 MiB | 4859.58 MiB |
| Simultaneous workflow + Ollama | 4737.70 MiB | 5080.22 MiB |
| Docker containers | Not captured | Not captured |

Both runs completed with exit code 0, final code passing fresh validation, and one additional simulated payment. The automatic run required no terminal decision. These are single-task recovery-workflow measurements with baseline/injection artifacts reused. They are not full-dataset measurements or a controlled estimate of automatic-approval overhead. Docker ran the tests, but its memory was not captured; accelerator coverage is also incomplete.

| Pilot | Workflow evidence | Memory report |
| --- | --- | --- |
| Interactive | `runs/a3-memory-pilot-014-drop/` | `runs/benchmarks/end-to-end-memory-20261205T094253210219Z/` |
| Automatic approve | `runs/a3-memory-autoapprove-014-drop/` | `runs/benchmarks/end-to-end-memory-20261205T094851142738Z/` |

The failed startup report `end-to-end-memory-20261205T093946810148Z` is excluded from successful measurements. These historical pilots did not isolate tracer overhead. Use the separately collected endsem allocation-control results above, not a subtraction of these live pilots.

### DeepSeek hosted midterm evaluation

$$
\begin{gathered}
\color{red}\textbf{Maximum reported output budget: 8,192 tokens per request.}\\
\color{red}\textbf{147/164 tasks fully evaluated; 17 tasks remain incomplete.}\\
\color{red}\textbf{No further full-task escalation due to limited API allowance.}
\end{gathered}
$$

**Fully evaluated does not mean passed.** The following matched comparison uses only tasks with completed baseline, injection and all four recovery evaluations. Its 453 additional checks are the applicable subset of the original 504; no new tests were added. The per-task budget is adaptive, not uniform. Generation-failed tasks are excluded, so these are conditional cohort results, not 164-task accuracy.

| Condition | Output | Evaluated tasks | Official passed / 147 | Additional passed / 453 | All checks passed / 147 | Recovered / eligible |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | Coder | 147 | 147/147 | 452/453 | 146/147 | — |
| Baseline | Tester | 147 | 147/147 | 453/453 | 147/147 | — |
| PM injection | Coder | 147 | 129/147 | 424/453 | 123/147 | — |
| PM injection | Tester | 147 | 146/147 | 450/453 | 146/147 | — |
| Drop | Coder | 147 | 147/147 | 452/453 | 146/147 | — |
| Drop | Tester | 147 | 147/147 | 453/453 | 147/147 | 1/1 |
| Stale | Coder | 147 | 147/147 | 452/453 | 146/147 | — |
| Stale | Tester | 147 | 146/147 | 450/453 | 146/147 | 1/1 |
| Retract | Coder | 147 | 147/147 | 452/453 | 146/147 | — |
| Retract | Tester | 147 | 147/147 | 453/453 | 147/147 | 1/1 |
| Both | Coder | 147 | 147/147 | 452/453 | 146/147 | — |
| Both | Tester | 147 | 147/147 | 453/453 | 147/147 | 1/1 |

HumanEval/158 is the sole baseline-passing final solution broken by injection in this cohort, and all four recovery modes recover it. Stale also fails another task. A single eligible recovery case cannot establish a general ordering of the methods. Excluding generation failures can inflate apparent accuracy; the original Qwen study evaluated all 164 tasks and used a different role-model assignment.

The table was aggregated from committed complete task evaluations. The archived combined HTML includes partial-phase evaluations for the 17 incomplete tasks as well, so it has varying evaluated counts and different totals. Both views are retained for transparency; do not compare their denominators interchangeably. The incomplete task IDs are 24, 32, 36, 39, 47, 75, 76, 91, 92, 94, 99, 116, 129, 132, 137, 145 and 160. Their remaining generation failures reported empty content after exhausting the configured reasoning/output allowance, not Docker test failures.

The two committed studies contain **$1.662757 in known estimated charges**, including unsuccessful and discarded attempts. Separate pilots/probes are excluded. Rates are $0.25 input / $0.75 output per million tokens; reasoning tokens are included within completion tokens once. One request attempt has no usage record, and estimates are not provider invoices. API-request time is reported separately from Docker evaluation; the hosted alias does not pin immutable model weights.

### Regression verification

All 22 unit tests passed during branch verification. They use simulated providers and mocked Docker where needed; actual live inference is separate.

That earlier 22-test verification predates the new benchmark scripts and automated decision option. The later 46-test endsem suite and fresh A.3 scenario/restart evidence above extend it; unresolved-validation and conflicting-decision controls are offline verification, not a claim that each branch occurred in every live task.

The A.1/R1/R3 integration passed **33 offline tests**, including new incremental
edit checkpoints, immutable experiment identities, interrupted-phase protection,
task/test/image-aware grade caches and PM restoration without a baseline trace.
Run `python -m unittest discover -v` here. These tests use fixtures/mocked services;
no new inference or Docker grading was performed during that earlier integration. The four-task
example added with that work has [incomplete grading evidence](runs/recovery-r1-20261205T074616072195Z/EVIDENCE_STATUS.md)
and must not be treated as independently verified test results.

## Remaining evaluation runs

The current endsem run has finished processing; Qwen is complete and DeepSeek retains explicit generation-failed/blocked phases. The committed evidence already covers eight A.1 edits, all four fresh A.3 approve/deny branches, persistent-memory modes, all-task Drop allocation controls, live sampled RSS, full restarts and repeated calls wherever dependencies completed.

- [x] Qwen: all 164 tasks, all 5,084 planned phases, including all extensions.
- [x] DeepSeek: all tasks processed with a fixed 8,192-token budget; all available phase evaluations and 43 generation failures/431 blocked phases preserved. This is not full completion of every task.
- [x] Paired scripted A.3 approve/deny scenarios and second-export restart checks for every eligible phase; 2,498 restart checks recorded.
- [x] Three isolated allocation trials per control on 164 Qwen and 148 DeepSeek Drop workflows; stage breakdowns preserved.
- [x] Persistent memory, matched full restart and three-per-role repeatability results collected with their actual denominators.
- [ ] If completing the 28 DeepSeek tasks with any missing extension is required, design a separately recorded completion experiment. `generation_failed` is terminal in this runner; ordinary resume does not retry it. Do not delete journals or overwrite the original study to force new calls.
- [ ] Obtain positive Docker memory observations and repeat live measurements under documented warm/cold conditions before claiming evaluator-memory coverage, variability or causal overhead.
- [ ] Extend tracer controls beyond Drop/approve to other contexts/decisions if that comparison is desired; it is not included in the current allocation summary.
- [x] Six separate Qwen loop/revision-code-fault studies merged, each with 164 completed tasks; see [LOOP.md](LOOP.md). The two-provider endsem plan remains linear.
- [ ] A DeepSeek loop run and the remaining factorial controls are not included in these six studies.

No inference rerun is needed to reproduce the current README tables. Preserve original studies, API journals, ledgers and hashes; use a new output folder and explicit settings for any changed experiment.

### Endsem verification

The pilot and offline-test records in the committed endsem folder pass; the recorded full offline suite has 46 tests. They cover mocked provider checkpoints, the actual adapters, memory algorithms, four recovery contexts, eight harmless edits, A.3 ledgers and tracer controls. Live outcomes are separate: 164 fully completed Qwen tasks and 136 fully completed DeepSeek tasks, with all partial evidence retained.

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
| `run_a3_live.py` | Coordinates one new recovery attempt and tracing, then fresh validation with interactive or explicitly simulated experiment authorization. |
| `run_a3_saved.py` | Runs scripted payment scenarios against saved recovery results. |
| `a3_payment.py` | Records the initial simulated payment and its artifact dependency. |
| `a3_check_recovery.py` | Checks source pairing, restored PM and recovered artifact integrity. |
| `a3_validate_fresh.py`, `a3_fresh_evidence.py` | Execute Docker validation and verify its code/test/evaluator hashes. |
| `a3_repayment.py` | Records proposals, decisions and simulated payments in the same graph; live proposals depend directly on recovered output. |
| `a3_action_ledger.py`, `a3_guarded_repayment.py` | Persist simulated outcomes transactionally and reuse them across report-export paths sharing the ledger. |
| `a3_interactive_fresh.py` | Uses terminal authorisation by default, supports simulated `--decision` scenarios after fresh validation, and preserves recorded outcomes on restart. |
| `a3_interactive.py` | Earlier interactive entry point using saved evaluations rather than fresh Docker checks. |
| `test_a3_*.py` | Payment, ledger and review-fix regression checks. |

### Benchmark implementation files

| File | Purpose |
| --- | --- |
| `benchmark_recovery_regression.py` | Compares injection-passing final solutions against recovery, with original baseline classification and task-level evidence. |
| `benchmark_tracer_memory.py` | Compares Python allocations during controlled saved-artifact replay, including tracing and A.3 processing. |
| `benchmark_end_to_end_memory.py` | Monitors process RSS during a supplied command and optionally observes Ollama and Docker memory separately. |

## Evidence preservation

Keep saved traces, generated code, evaluations, and hashes unchanged. Write new experiments into separate study folders.

Some historical checkpoints contain original Mac paths. Refer to the main README's portability notes before resuming a relocated checkpoint.

The prototype does not implement a competition website, real financial transactions, refunds/reversals, or support escalation. Deduplication is scoped to the retained ledger for one simulation, not all possible output directories. These are scope limits of this A.3 prototype, not claims of complete recovery from arbitrary irreversible actions.
