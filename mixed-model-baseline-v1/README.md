# Experiment Evidence Index

For the project overview, setup, execution instructions, contributors, and findings, see the [main README](../README.md).

This page identifies the saved studies used in the final comparison.

It also documents the opt-in A.3 external-action prototype below. Original baseline, injection and recovery commands remain unchanged; they do not automatically make simulated payments.

The A.3 wrapper builds on `recover_pm_m5.recover_task()`, `CallGraph`, `CallRecorder`, `RoleModelGraph`, the four existing context modes, and the Docker evaluator. It adds sensitive-action records, fresh validation, explicit repayment approval and a persistent SQLite ledger. `lineage.py` and the original runners are unchanged.

The scenario starts with a saved injected final solution and a completed simulated $1 competition-entry payment. Recovery does not undo that payment. One recovery attempt produces corrected code; failed or unresolved validation blocks repayment. If every official and additional check passes, `APPROVE` allows one additional simulated charge, `DENY` allows none, and Enter leaves the operation pending. A recorded approval authorises one operation once, not unlimited repetitions.

## Final report

Open [final_project_comparison.html](runs/final_project_comparison.html) locally in a browser.

The report contains per-task test outcomes, code comparisons, lineage evidence, token usage, and runtime measurements.

The separate [DeepSeek combined report](runs/ucsd-deepseek-midterm-8192/combined-report/report.html) covers the hosted midterm workflow. It preserves partial task evidence; the [DeepSeek results below](#deepseek-hosted-midterm-evaluation) use the same 147 fully evaluated tasks in all six conditions. Download/open either HTML locally or use VS Code Live Preview.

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

Local output: `runs/benchmarks/regression-baseline-context-20261205T091226631232Z/`. Its `per_task.csv` includes failed-check sets for inspection. Results use historical evaluations, which lack recovery test-content hashes. Generated outputs are local unless explicitly committed.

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

The failed startup report `end-to-end-memory-20261205T093946810148Z` is excluded from successful measurements. No numeric tracer-overhead result has yet been collected in this session; do not infer it by subtracting the two live pilots.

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

That verification predates the new benchmark scripts and automated decision option. The automatic-approve live pilot passed, but deny/failure/restart/conflicting-decision paths for the new option still require focused verification.

The A.1/R1/R3 integration passed **33 offline tests**, including new incremental
edit checkpoints, immutable experiment identities, interrupted-phase protection,
task/test/image-aware grade caches and PM restoration without a baseline trace.
Run `python -m unittest discover -v` here. These tests use fixtures/mocked services;
no new inference or Docker grading was performed during integration. The four-task
example added with that work has [incomplete grading evidence](runs/recovery-r1-20261205T074616072195Z/EVIDENCE_STATUS.md)
and must not be treated as independently verified test results.

## Remaining evaluation runs

Full runs are deferred; preserve current evidence and use separate folders for intentional new studies.

- [ ] **Tracer comparison:** collect all 164 saved tasks across four contexts, with approve/deny A.3 scenarios and repeated isolated trials. Use separate per-task reports; the current script is a single-task runner, not a full-dataset launcher. Aggregate report provenance and memory distributions.
- [ ] **Fresh live A.3:** evaluate all 164 tasks in Drop, Stale, Retract and Both, with fresh validation and monitored memory. Saved-evidence payment evaluation for all four modes is already complete.
- [ ] **Decision comparison:** if comparing approve and deny, branch independent scenario ledgers from the same recovered artifact/evidence. Rerunning the models independently would confound code-generation variation with authorization policy.
- [ ] **Entire experimental sequence:** monitor a fresh baseline, paired PM injection and original recovery studies if claiming whole-sequence memory. Current A.3 pilots reuse upstream artifacts. Preserve injection/baseline hash pairing; the existing injection package cannot silently be attached to a new baseline.
- [ ] **Memory coverage and repetition:** capture Docker memory successfully, document warm/cold model state and sampling, and repeat pilots/full measurements before reporting variability or general overhead claims.
- [ ] **Checks:** verify automated deny, failed/unresolved validation, restart and conflicting decisions, plus focused benchmark checks. Do not describe the earlier 22-test result as verification of these new changes.

No fresh model run is needed to reproduce the current regression table. Numeric tracer results, full-dataset live memory results, and Docker-inclusive memory results remain pending.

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
