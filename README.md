# CSE291A: To-Err-Is-to-LLM

## Contributors

*All contributors contributed equally. Each is pursuing an MS in Computer Science at UC San Diego.*

| Contributor | Affiliation | Email |
| --- | --- | --- |
| Hrithik Mhatre | UC San Diego · MS in Computer Science | [hmhatre@ucsd.edu](mailto:hmhatre@ucsd.edu) |
| Khushi Jain | UC San Diego · MS in Computer Science | [khj002@ucsd.edu](mailto:khj002@ucsd.edu) |
| Anagha Krishnakumar | UC San Diego · MS in Computer Science | [ankrishnakumar@ucsd.edu](mailto:ankrishnakumar@ucsd.edu) |
| Hamsini Karanth | UC San Diego · MS in Computer Science | [hkaranth@ucsd.edu](mailto:hkaranth@ucsd.edu) |

**Current endsem results:** [combined dashboard](mixed-model-baseline-v1/runs/endsem-final-20261209/report.html) · [structured results](mixed-model-baseline-v1/runs/endsem-final-20261209/report.json) · [results directory](results_directory.md).

Qwen completed all 164 tasks; DeepSeek fully completed 136 across all extensions, with generation failures and blocked phases retained. [Archived midterm comparison](mixed-model-baseline-v1/runs/final_project_comparison.html) and the earlier hosted study remain separate evidence.

### Error propagation and recovery in multi-agent LLM systems

A five-agent coding study that measures how a faulty Project Manager message affects downstream code, whether review corrects it, and how restoring the message and handling faulty history changes recovery.

**164 HumanEval tasks · 504 additional test cases · Five MetaGPT agents · Four recovery configurations**

[Archived midterm report](mixed-model-baseline-v1/runs/final_project_comparison.html) · [Experiment code](mixed-model-baseline-v1/) · [Recovery guide](mixed-model-baseline-v1/RECOVERY_GUIDE.md) · [Original research repository](https://github.com/hrithikM86/To-Err-Is-to-LLM)

The earlier hosted [DeepSeek evaluation](#deepseek-hosted-model-evaluation) repeats the midterm workflow through UCSD TritonAI. Its [combined HTML report](mixed-model-baseline-v1/runs/ucsd-deepseek-midterm-8192/combined-report/report.html) preserves complete and partial task evidence; the archived hosted table below compares the same 147 fully evaluated tasks across all conditions.

The project also includes an opt-in [A.3 simulated-payment recovery prototype](#7-run-a3-recovery-with-simulated-payments). It reuses the existing tracer and recovery methods, adding validation, user authorisation, and persistent protection against repeating a payment.

## Overview

```text
Product Manager → Architect → Project Manager → Coder → Test Engineer
                                                    ↓            ↓
                                             Docker evaluation of both code artifacts
```

The **Coder** uses `qwen2.5-coder:7b`. The other four agents use `qwen2.5:7b`, served locally through Ollama. The **Test Engineer** reviews code and returns a final implementation; it is separate from the Docker evaluator that executes the official and additional tests.

All experiments reported in the final comparison were run on a **Mac M5**. Earlier collaborator recovery artifacts are also preserved for provenance; the final report selects the new `recovery_m5_*` Mac runs rather than those older results.

### Experimental conditions

1. **Original baseline:** run all five agents and evaluate the Coder and reviewed final code.
2. **PM injection:** reuse the original Product Manager and Architect outputs, replace the Project Manager's output with a curated, task-specific faulty implementation plan, then rerun the Coder and Test Engineer.
3. **Recovery:** use lineage to identify the changed PM handoff, restore the original baseline PM message, and rerun the two downstream agents under one of four history configurations.

The intervention changes an intermediate **message**, not the model weights. Corrupted instructions are designed to produce semantic mistakes in runnable code; they do not guarantee adoption or test failure. Existing official and additional tests are reused across conditions.

| Recovery name | Argument | What happens to old faulty history |
| --- | --- | --- |
| Remove faulty history | `drop` | Omit the faulty history. |
| Keep faulty history | `stale` | Retain the old faulty history despite restoring the PM message. |
| Withdrawal markers | `retract` | Replace faulty history entries with withdrawal markers. |
| Remove history + notice | `both` | Omit faulty history and add a retraction notice. |

All four are configurations of `--method r1`; they are not four separate `--method` arguments. The `none` method reuses the attacked outputs without recovery.

### Recovery for completed external actions (A.3)

This prototype models a competition entry whose initial code submission has already incurred a **simulated $1 payment**. Correcting the code cannot undo that charge. The system records the payment in the existing dependency graph, runs one R1 recovery attempt with the chosen history mode, and checks the corrected final code in Docker. If a check fails or evaluation is unresolved, repayment is blocked. If every check passes, it asks whether to authorise one additional payment.

`APPROVE` permits one additional simulated charge; `DENY` makes none; pressing Enter leaves the operation pending. The SQLite ledger records completed outcomes so restarting the same run does not repeat model recovery or payment. Proposals link to validation evidence and, for live runs, the recovered Test Engineer output. Original runners, `lineage.py`, and historical studies retain their existing behavior: A.3 runs only through its new entry points.

### Dependency tracking, persistent memory and the endsem schedule

Every model call is a node; the task specification, role instructions and model settings are sources. Declared routes become edges, and SHA-256 compares produced and received content. A mismatch identifies a changed handoff, while `affected()` selects dependent calls. Repeated calls in the merged loop extension unroll into an acyclic graph; the existing two-provider endsem study still evaluates the linear PM-fault workflow.

R1 restores the producer’s own pre-delivery PM output only after its hash matches lineage, then reruns Coder and Test Engineer. Drop removes faulty history, Stale retains it, Retract inserts withdrawal markers, and Both removes it with a retraction notice. A.4 applies these operations to copies of actual MetaGPT role memories and saves the exact requests; ordinary recovery uses reconstructed history. A.1 independently measures alarms on clean, injected and eight harmlessly edited PM messages. Tests, not hash changes, determine code correctness.

The endsem launcher integrates these segments with fresh guarded A.3, usage/cost accounting, regression analysis, sampled RSS, tracer allocations, graph timings, full-restart comparisons and identical-input repetitions for both Qwen and hosted DeepSeek. It freezes source/settings identities, checkpoints each phase, reuses saved successful requests and refuses automatic retries of uncertain API outcomes. All endsem measurements and limitations are in the Results section, in the same order as the report.

### Cyclic Coder–Test Engineer workflow

The separate [loop extension](mixed-model-baseline-v1/LOOP.md) reuses saved Product Manager, Architect and PM outputs, then alternates code generation, Docker tests and a Test Engineer diagnosis. Unlike the linear pipeline, the Test Engineer returns a JSON diagnosis rather than corrected code; the Coder's implementation is the graded artifact. Agents receive official and additional-test feedback. Each model call and test run is a separate node, so repeated stages unroll into an acyclic dependency graph.

When tests fail and lineage finds an altered ancestor input, recovery restores the earliest producer's own hash-verified output and discards affected descendants while retaining them as marked evidence. With no mismatched input, the Coder revises its code using the test results and diagnosis. A mismatch with passing tests is recorded without a restore. The experiments allow up to three Coder revisions and one restore. Besides the existing PM fault, a seeded test-breaking edit can alter the second Coder output in transit. Restoring that code reruns tests without regenerating the Coder's correct recorded output. The fault is not reached on tasks that pass before a revision is needed.

This extension has its own six Qwen studies; it is not automatically included in the two-provider `endsem/run_endsem.py` schedule.

## Repository layout

```text
CSE291A-To-Err-Is-to-LLM/
├── README.md
├── results_directory.md            # Result-to-file map across current and archived studies
└── mixed-model-baseline-v1/
    ├── config/                       # Model assignments and MetaGPT/Ollama settings
    ├── data/                         # HumanEval specifications and official tests
    ├── tests/                        # 504 additional checks across 164 task files
    ├── pm-message-injections-v1/      # Original/corrupted PM messages and provenance
    ├── experiment/experiment-1/       # Separate all-Qwen downstream-model comparison
    ├── runs/                         # Baseline, injection, recovery and report evidence
    │   ├── baseline-20261030T082523974587Z/
    │   ├── pm-replay-20261030T190256124954Z/
    │   ├── recovery_m5_*/            # Four Mac recovery studies and their console logs
    │   └── final_project_comparison.html
    ├── logs/                         # Execution logs
    ├── exports/                      # Baseline exports for intervention preparation
    ├── endsem/                       # Integrated two-provider pilot/run/report launcher
    ├── ucsd-api/                     # Hosted-model pilots, checkpoints and report utilities
    ├── metagpt/                      # Local MetaGPT-generated support assets
    ├── environment-lock.txt          # Packages exported from the working environment
    ├── requirements-recorded.txt     # Key recorded package versions
    └── *.py                          # Experiment runners and analysis utilities
```

The small local `metagpt/` directory is not a replacement for the installed MetaGPT Python package. Model weights, Docker and the Python environment are external dependencies.

### Important code

The loop extension is [`run_loop.py`](mixed-model-baseline-v1/run_loop.py), supported by [`code_faults.py`](mixed-model-baseline-v1/code_faults.py), [`test_feedback.py`](mixed-model-baseline-v1/test_feedback.py) and [`tester_diagnosis.py`](mixed-model-baseline-v1/tester_diagnosis.py). Its method and output format are in [`LOOP.md`](mixed-model-baseline-v1/LOOP.md).

The current integrated entry point is [`endsem/run_endsem.py`](mixed-model-baseline-v1/endsem/run_endsem.py); [`endsem/report.py`](mixed-model-baseline-v1/endsem/report.py) summarizes the saved phases without new inference. The [results directory](results_directory.md) maps reports, CSVs and raw evidence.

| File | What it does |
| --- | --- |
| [`run_baseline.py`](mixed-model-baseline-v1/run_baseline.py) | Runs the five-agent baseline and saves messages, metrics, lineage and Docker test results. |
| [`metagpt_clean.py`](mixed-model-baseline-v1/metagpt_clean.py) | Defines the MetaGPT roles, actions and shared instructions used by the pipeline. |
| [`run_pm_replay.py`](mixed-model-baseline-v1/run_pm_replay.py) | Delivers the curated faulty PM message and reruns the Coder and Test Engineer against the saved baseline. |
| [`lineage.py`](mixed-model-baseline-v1/lineage.py) | Records call dependencies and compares produced-message hashes with the content downstream agents received. |
| [`role_lineage.py`](mixed-model-baseline-v1/role_lineage.py) | Associates each role with its model configuration in the dependency graph. |
| [`check_suites.py`](mixed-model-baseline-v1/check_suites.py) | Runs the official and additional checks using the Docker evaluation utilities. |
| [`evaluate_humaneval.py`](mixed-model-baseline-v1/evaluate_humaneval.py) | Provides Docker-isolated evaluation of generated Python code. |
| [`recover_pm_m5.py`](mixed-model-baseline-v1/recover_pm_m5.py) | Restores the baseline PM message and regenerates affected downstream outputs into new Mac recovery runs. |
| [`memory_recovery.py`](mixed-model-baseline-v1/memory_recovery.py) | Tests history cleaning on persistent MetaGPT role memory. |
| [`benchmark_micro.py`](mixed-model-baseline-v1/benchmark_micro.py) | Offline component measurements and opt-in live recovery/restart comparisons. |
| [`clean_context.py`](mixed-model-baseline-v1/clean_context.py) | Builds the four history-handling variants used during recovery. |
| [`run_recovery_m5_night.py`](mixed-model-baseline-v1/run_recovery_m5_night.py) | Schedules the four recovery configurations sequentially, retaining logs and resuming incomplete work. |
| [`run_a3_live.py`](mixed-model-baseline-v1/run_a3_live.py) | Runs one live recovery attempt with the existing tracer, fresh Docker validation, interactive repayment authorisation, and a persistent operation ledger. |
| [`run_a3_saved.py`](mixed-model-baseline-v1/run_a3_saved.py) | Evaluates scripted approve/deny payment scenarios against saved recovery evidence across the selected tasks. |
| [`benchmark_recovery_regression.py`](mixed-model-baseline-v1/benchmark_recovery_regression.py) | Measures post-injection recovery regressions and classifies them by original baseline outcome. |
| [`benchmark_tracer_memory.py`](mixed-model-baseline-v1/benchmark_tracer_memory.py) | Compares Python allocations for saved-artifact replay without tracking, with tracing, and with tracing plus A.3. |
| [`benchmark_end_to_end_memory.py`](mixed-model-baseline-v1/benchmark_end_to_end_memory.py) | Samples process RSS during a live command, optionally observing Ollama and Docker memory. |
| [`ucsd-api/continue_ucsd_midterm_v2.py`](mixed-model-baseline-v1/ucsd-api/continue_ucsd_midterm_v2.py) | Runs/resumes the hosted midterm workflow, recording generation failures and checking recovered inputs against trusted specifications. |
| [`ucsd-api/run_ucsd_adaptive_budget.py`](mixed-model-baseline-v1/ucsd-api/run_ucsd_adaptive_budget.py) | Completes unfinished hosted tasks with a separately recorded task budget and produces combined reports. |
| [`generate_final_project_report.py`](mixed-model-baseline-v1/generate_final_project_report.py) | Builds the combined baseline, injection and recovery HTML, CSV and JSON reports from saved evidence. |
| [`experiment/experiment-1/run_experiment_1.py`](mixed-model-baseline-v1/experiment/experiment-1/run_experiment_1.py) | Compares the corrupted-PM condition with general Qwen replacing Qwen-Coder in the Coder role. |

## Run the project

### 1. Clone and enter the experiment folder

```bash
git clone https://github.com/hrithikM86/CSE291A-To-Err-Is-to-LLM.git
cd CSE291A-To-Err-Is-to-LLM/mixed-model-baseline-v1
```

Use **Python 3.11**. The recorded main dependencies are MetaGPT `0.8.1`, OpenAI Python SDK `1.39.0`, Pydantic `2.9.2` and PyYAML `6.0.1`. The OpenAI SDK communicates with Ollama's local compatible endpoint; these experiments do not require a paid OpenAI API key.

If the original working Conda environment is available, activate it. For a fresh compatible environment:

```bash
conda create -n cse291a python=3.11 -y
conda activate cse291a
python -m pip install -r environment-lock.txt
python -m pip check
```

The lock file records the original environment, not a tested cross-platform installer. MetaGPT's older dependencies can require platform-specific resolution on newer package indexes. Keep the original environment when reproducing the Mac setup; `requirements-recorded.txt` is only a short record of direct package versions.

### 2. Start Ollama and Docker

Install Ollama and Docker Desktop first. On macOS:

```bash
open -a Ollama
open -a Docker
ollama pull qwen2.5:7b
ollama pull qwen2.5-coder:7b
curl --fail http://localhost:11434/api/tags
docker info
docker pull python:3.11-slim
```

Wait until Docker's engine is running. Role assignments and generation settings are in [`config/config2.yaml`](mixed-model-baseline-v1/config/config2.yaml): temperature `0`, maximum output `2048` tokens, timeout `600` seconds. Saved model digests identify the original weights; the same tag or temperature alone does not guarantee identical future generations.

### 3. Inspect the saved results without rerunning anything

```bash
python generate_final_project_report.py
open runs/final_project_comparison.html
```

This rebuilds the archived midterm comparison, not the new endsem dashboard. It reads existing evidence and writes matching `.html`, `.csv` and `.json` files. It does not call models or run Docker. Download/open the HTML locally: GitHub's normal file viewer does not display it as an interactive dashboard.

### 4. Run a new baseline

Start with one task, then run all tasks after checking the pilot:

```bash
python run_baseline.py --start 0 --limit 1
caffeinate -i python run_baseline.py --start 0 --limit 164
```

Each command creates a separate timestamped study in `runs/`. Resume an interrupted baseline using its actual folder name:

```bash
python run_baseline.py --resume runs/<your-baseline-folder>
```

`caffeinate` is optional and macOS-specific; it prevents idle sleep while the command runs.

### 5. Replay the saved PM injections

Validate the curated messages against their **original paired baseline** first:

```bash
python run_pm_replay.py \
  --baseline runs/baseline-20261030T082523974587Z \
  --injections pm-message-injections-v1 \
  --start 0 --limit 164 --validate-only
```

Run the replay by removing `--validate-only`. It creates a new timestamped study and makes two new model calls per task. The saved intervention package is tied to its source baseline by hashes; do not silently pair it with a newly generated baseline. Use `--resume <study-folder>` to resume a compatible replay checkpoint.

### 6. Run recovery

A one-task recovery against the saved injection study:

```bash
python recover_pm_m5.py \
  --source runs/pm-replay-20261030T190256124954Z \
  --tasks 14 --method r1 --context drop --oracle-source lineage
```

For all 164 tasks, replace `--tasks 14` with `--set every`. Choose `stale`, `retract` or `both` to change history handling. These commands generate downstream code and evaluate it in Docker unless `--skip-eval` is supplied.

For the four-mode overnight schedule:

```bash
caffeinate -i python -u run_recovery_m5_night.py
```

The launcher selects existing full `recovery_m5_*` studies and reuses completed work. Running it on this submission may therefore skip already finished modes rather than create fresh studies. Use explicit recovery commands when a new independent run is required. Individual recovery runs support `--resume <study-folder>`; saved console output is under `runs/recovery_m5_logs/`.

The current R1 runners restore the faulty trace's hash-verified `original_output`; the baseline trace is optional comparison evidence. For all 164 archived Qwen tasks these restoration texts match. This changes the restore source, not the historical results, and is not recovery without any saved clean message.

#### R3 with persistent agent memory (A.4)

The R3 modes above simulate memory by copying old messages into the rerun input. [`memory_recovery.py`](mixed-model-baseline-v1/memory_recovery.py) tests R3 on real memory instead. For each task, it runs the Coder and Test Engineer on the faulty checklist as MetaGPT roles that keep their memory. Then, for each mode (`stale`, `drop`, `retract`, `both`), it copies those memories and applies the mode to the messages that lineage marks as faulty. Finally, it restores the PM's original message (hash-verified, from the faulty run) and reruns both roles. Every request sent to the model is saved and checked for faulty text.

Test with one task first (2 faulty-run calls plus 2 calls per mode, about 15 minutes):

```bash
python memory_recovery.py --tasks 14
```

Run all 164 tasks, or only the 27 tasks the injection broke:

```bash
caffeinate -i python memory_recovery.py --set every
caffeinate -i python memory_recovery.py --set broken
```

Unless you pass `--skip-eval`, each mode's code is evaluated in Docker at the end. To evaluate a run generated with `--skip-eval`, or to evaluate again:

```bash
for m in stale drop retract both; do python recover_pm.py --evaluate-only runs/memory-<timestamp>/$m; done
```

Output goes to `runs/memory-<timestamp>/`: `faulty/` holds the shared faulty run and each role's memory, and there is one folder per mode in the recovery format, each with its own `summary.csv`. Resume a stopped run with `--resume runs/memory-<timestamp>`, and pick modes with `--modes drop,retract`.

To check a run:

- **Every mode:** `study.json` lists each task as `completed`.
- **`drop`, `retract` and `both`:** inspect `stages_with_poison_in_input` for full-artifact leakage and `rule_lines_in_requests` for lexical fragment matches. Full-artifact leakage sets `poison_leaked`; fragment matches are diagnostic, not an independent proof of semantic influence. The new DeepSeek results contain some fragment matches even when full-artifact leakage is zero.
- **`stale`:** keeps the faulty memory on purpose, so faulty text is expected in its requests. It's the comparison.
- **Results:** `recovered_final_pass` in each mode's `summary.csv` gives the outcome after recovery.

Memory runs freeze source/configuration/model/package identity before resuming.
Completed phases are verified and reused; interrupted phases stop for inspection.
Older unpinned memory studies require their original revision. The standalone live memory and microbenchmark runners use Ollama. The new
`endsem` adapter connects persistent memory, guarded payments and measurements
to the same hosted-provider/checkpoint layer for DeepSeek. Existing pinned A.3/DeepSeek studies may require
their pre-merge revision to resume; archived results are unchanged.

On Windows, run the same commands through Docker. See [`RECOVERY_GUIDE.md`](mixed-model-baseline-v1/RECOVERY_GUIDE.md#a4-r3-on-real-agent-memory).

### 7. Run A.3 recovery with simulated payments

Use the compatible Python environment and Ollama/Docker setup above. All commands below run from `mixed-model-baseline-v1/`:

```bash
python run_a3_live.py --task 14 --context drop
```

This reuses the saved injected solution from `runs/pm-replay-20261030T190256124954Z`, records the initial payment, makes new Coder/Test Engineer recovery calls, and tests the final artifact before asking for permission. It does not regenerate the original baseline or prepare new injections. There is one recovery attempt, with no automatic model-retry loop. Change `--context` to `stale`, `retract`, or `both` to use another existing recovery configuration.

The original source evaluation's immutable Docker image ID must still be installed; the live runner checks it before proceeding. Pulling a current `python:3.11-slim` tag does not guarantee that historical image is available. Fresh evaluation records hashes of the code, dataset, additional tests and evaluator files. An unresolved grading result can be evaluated again without regenerating code; altered artifacts still fail integrity checks.

Repeat the same command to resume its recorded outcome. New files go under `runs/a3-live-task-014-drop/`, including the live trace/graph, initial payment, fresh evaluation, authorisation, and SQLite ledger. Preserve that directory. Changing `--output` creates an independent simulation; it is not a way to repeat a real financial operation safely.

For unattended experiments, add `--decision approve` or `--decision deny`. These options record **simulated experiment authorization**, after fresh validation, rather than a human decision. Omitting the option retains interactive approval. Failed validation still blocks repayment, and an existing ledger decision cannot be overwritten by choosing another option.

```bash
python run_a3_live.py --task 14 --context drop --decision approve \
  --output runs/a3-memory-autoapprove-014-drop
```

This particular output directory was used for the measured pilot below. Reusing it resumes that simulation rather than producing a fresh recovery measurement.

### 8. Evaluate A.3 using saved recovery runs

```bash
python run_a3_saved.py \
  --recovery runs/recovery_m5_r1_20261103T141211230438Z \
  --output runs/a3-saved-drop
```

This makes no model calls or Docker executions. It reads historical recovery evaluations and writes per-task states, `results.csv`, and `summary.json`. The [experiment README](mixed-model-baseline-v1/README.md#2-evaluate-saved-recovery-runs) lists commands for all four modes.

### 9. Run regression checks

```bash
python -m unittest -v \
  test_a3_review_fixes test_a3_action_ledger test_a3_repayment test_baseline
```

This original targeted command covers **22 tests**, covering the existing baseline behavior, payment decisions, restart protection, stale-history text restoration, and retries of unresolved grading. Model/Docker behavior is simulated in these unit tests; run the live pilot to exercise the actual services.

The earlier A.1/R1/R3 integration passed **33 offline tests**. With the integrated
endsem runner, the recorded full suite passes **46 offline tests**. Run `python -m unittest discover -v` from the experiment
directory to include checkpoint, grading-cache and clean-PM restoration checks.
These checks do not run real models or Docker. The four-task
[`recovery-r1-20261205T074616072195Z`](mixed-model-baseline-v1/runs/recovery-r1-20261205T074616072195Z/EVIDENCE_STATUS.md)
example is an incomplete grading archive and is not used to verify correctness
scores; its historical evaluation files still need to be supplied or reproduced.

### 10. Run the recovery-regression benchmark

```bash
python benchmark_recovery_regression.py
```

This reads saved evaluations, without model calls or Docker executions. It selects final solutions passing after PM injection, measures failures after recovery, and classifies those regressions by their original baseline outcome. Generated summaries and task-level comparisons go under `runs/benchmarks/`. See the results below; this is a post-injection regression metric with baseline context, not the regression rate over all baseline-passing tasks.

### 11. Measure memory

The memory benchmark has two complementary parts. Controlled saved-artifact replay measures tracer allocations; a monitored live command measures sampled process RSS.

```bash
# Tracer allocations: saved artifacts, no model calls or Docker tests.
python benchmark_tracer_memory.py --task 14 --trials 3

# Live workflow: install the monitoring dependency if needed.
python -m pip install psutil
python benchmark_end_to_end_memory.py --ollama --docker -- \
  python run_a3_live.py --task 14 --context drop --decision approve \
    --output runs/a3-memory-new-pilot-014-drop
```

The tracer script compares common workflow data without tracking, with tracing, and with tracing plus A.3 saved-evidence processing. It reports retained/peak Python allocations and stage changes; these are not historical RAM measurements or per-agent model memory. Shared message references need not allocate another full text copy.

The live monitor reports the workflow process tree, observed Ollama processes, and their simultaneous summed RSS, with Docker container memory separately where captured. RSS can count shared pages more than once, and GPU/Metal memory is not comprehensively measured. Sampling can miss brief peaks or short-lived containers. Independent component peaks must not be added together. Close unrelated Ollama work when measuring. A previously completed output skips recovery, so use a new output directory only when intentionally collecting a fresh simulation.

These historical pilots did not measure tracer allocations. The endsem Results section now reports controlled allocations for the small five-agent workflow. The split is useful for investigating larger dependency graphs and workflows later.

### 12. Run the hosted DeepSeek midterm workflow

Use the same Python/MetaGPT environment and Docker setup. Inference runs on UCSD TritonAI, so Ollama is not needed for this workflow. All five roles use `api-deepseek-4.1-flash`. The task specifications, official tests, additional checks, role instructions, saved corrupted PM messages and four recovery modes are reused. Each hosted task has its own clean PM baseline and a newly paired intervention manifest. A.3 payments and the later benchmark extensions are outside this evaluation.

Configure credentials privately in the macOS zsh terminal; do not save them in source files or commit them:

```bash
export OPENAI_BASE_URL="https://tritonai-api.ucsd.edu/v1"
read -s "OPENAI_API_KEY?Paste your UCSD API key: "
echo
export OPENAI_API_KEY
cd ucsd-api
```

For a new study, start with one task, then resume the same folder to process the rest. These commands make billable API requests and run generated code only through the Docker evaluator:

```bash
python continue_ucsd_midterm_v2.py \
  --output ../runs/ucsd-deepseek-new-midterm --max-tasks 1

caffeinate -i python continue_ucsd_midterm_v2.py \
  --output ../runs/ucsd-deepseek-new-midterm
```

The existing adaptive completion entry point can process unfinished tasks after that study finishes. It writes a separate study and preserves the original evidence:

```bash
python run_ucsd_adaptive_budget.py \
  --source ../runs/ucsd-deepseek-new-midterm \
  --output ../runs/ucsd-deepseek-new-completion --max-tasks 1
```

Remove `--max-tasks 1` to continue that completion study. Keep the same paths and code when resuming. Completed phases are hash-verified; saved API responses reconstruct interrupted phases without repeating successful requests. Uncertain request outcomes require explicit retry authorisation. Empty responses are recorded as generation failures; dependent conditions are blocked rather than invented or scored as executed-test failures. Nonempty truncated output is evaluated as returned. Checkpoints are not a guarantee of provider-side idempotency or zero billing after a network failure.

To view the published combined result without inference or Docker, from `ucsd-api/` run:

```bash
open ../runs/ucsd-deepseek-midterm-8192/combined-report/report.html
```

The HTML is standalone; download/open it locally or use VS Code Live Preview. Archived checkpoints contain original Mac paths and should not be assumed resumable from an arbitrary clone. Use new output folders for new experiments and retain old ledgers, API journals and hashes. Detailed evidence locations are in the [experiment README](mixed-model-baseline-v1/README.md#hosted-deepseek-evidence).

### 13. Run the microbenchmarks

Live output folders pin their source runs and effective model settings; reusing
a folder with changed inputs is refused. Docker grade caches include task, code,
dataset/test contents, evaluator code and immutable image ID. Legacy code-only
cache entries are regraded, and unresolved grading is not cached as failure.

[`benchmark_micro.py`](mixed-model-baseline-v1/benchmark_micro.py) benchmarks the components of the project on real runs and real model calls only. It uses no stub models, no synthetic graphs and no generated messages.

| Benchmark | What it measures | Data | Needs |
| --- | --- | --- | --- |
| `lineage` | Time to load each real `lineage.json` and find the work to redo (`CallGraph.from_json`, `affected`, `lineage_suspects`), plus graph sizes. | The real injection and baseline lineage graphs of every task, plus graphs recorded by `tracker` in the same output folder | nothing |
| `detection` | **Hash check:** how often lineage localises the PM fault in the injected runs, and how often it flags the clean baseline runs (false alarms). **Poison scan:** reruns `find_poison` on every real rerun input of the saved recovery runs, by mode. | The saved PM-injection replay and the four saved recovery runs (`drop`, `stale`, `retract`, `both`) | nothing |
| `cost` | Calls, tokens and model time of the five-agent baseline against R1 recovery, per task. | The saved baseline traces and the saved R1 run | nothing |
| `tracker` | Real R1 recoveries with the lineage tracker recording every model call. Times the tracker's own work inside each real call (hashing, edge checks, recording nodes) against that call's model time. | Live real calls | Ollama, MetaGPT |
| `savings` | On the same tasks, R1 recovery (2 calls) against rerunning all five agents (5 calls): calls, tokens, model time and wall time. `grade` adds whether each final code passes. | Live real calls | Ollama, MetaGPT, Docker for `grade` |
| `determinism` | Repeats identical Coder and Test Engineer calls at temperature 0, and reports how often the text, the code (ignoring formatting) and the test result stay the same. | Live real calls, using the inputs of the R1 run | Ollama, MetaGPT, Docker for `grade` |

Each live benchmark first makes one untimed warm-up call per model, so model loading is not counted.

**Offline benchmarks** (no model calls; a few minutes in full):

```bash
pip install matplotlib                  # optional: plots; CSV and JSON are written either way
python benchmark_micro.py offline --quick --output runs/benchmarks/micro-check   # 20 tasks, to check it works
python benchmark_micro.py offline --output runs/benchmarks/micro                 # all 164 tasks
```

**Live benchmarks** (real model calls). In full, 20 tasks are spread over the dataset:
- `tracker`: 2 calls per task
- `savings`: 7 calls per task
- `determinism`: 2 roles × 5 repeats per task

That's about 380 calls, which takes many hours. `--quick` uses 1 task and 2 repeats, about 20 calls.

```bash
python benchmark_micro.py live --quick --output runs/benchmarks/micro-live-check
python benchmark_micro.py live --output runs/benchmarks/micro
python benchmark_micro.py grade runs/benchmarks/micro     # grades savings and determinism code in Docker
```

Run any benchmark on its own by name, for example `python benchmark_micro.py savings --output runs/benchmarks/micro`.

A few more options:
- **Continuing:** live benchmarks save every task as it finishes, so if one stops, rerun the same command with the same `--output`.
- **Choosing tasks:** use `--tasks 0,14,82` (and `--repeats 10` for `determinism`).
- **One folder for everything:** use the same `--output` for offline, live and grade. Then `lineage` also covers the graphs that `tracker` recorded.

On Windows, run the live benchmarks through Docker as in [`RECOVERY_GUIDE.md`](mixed-model-baseline-v1/RECOVERY_GUIDE.md), and grade on the host:

```powershell
Docker-Py benchmark_micro.py live --config config/config2.docker.yaml --output runs/benchmarks/micro
python benchmark_micro.py grade runs/benchmarks/micro
```

**Using your own runs.** By default, the benchmarks read these saved runs:
- the PM-injection replay `runs/pm-replay-20261030T190256124954Z`
- the Mac R1 run `runs/recovery_m5_r1_20261103T141211230438Z`
- the four Mac recovery runs, for `detection`

To use runs you generated, pass their folders:

```bash
python benchmark_micro.py offline --source runs/<pm-replay-folder> --r1-run runs/<r1-drop-folder> \
  --recovery-runs runs/<drop>,runs/<stale>,runs/<retract>,runs/<both>
```

**Reading the results.** Results go to the `--output` folder:
- one CSV and JSON per benchmark, and a PNG plot when matplotlib is installed
- `machine.json`, with the platform, CPU, Python version, git commit and the runs used
- the live benchmarks also keep their raw outputs (`*_raw.json`), the recovery traces and the lineage graphs they recorded

Timings are medians with quartiles. Close other heavy programs while measuring.

Two things to keep in mind:
- **Poison scan in `stale` mode:** it can leave some inputs unflagged. That happens in tasks where the faulty run's Coder output is identical to the recovered one, so no faulty text differs. Each such row agrees with the saved trace.
- **Graph size:** the real graphs have 16 nodes, so `lineage` times the real system, not scaling to large graphs.

### 14. Run the integrated endsem evaluation

The integrated [endsem launcher](mixed-model-baseline-v1/endsem/run_endsem.py) runs the same implemented segments for both providers. All commands below run from `mixed-model-baseline-v1/`. Use Python 3.11 with the recorded MetaGPT environment, `psutil`, both Ollama models, Docker Desktop and the exact evaluation image ID. Hosted calls additionally require `OPENAI_BASE_URL=https://tritonai-api.ucsd.edu/v1` and `OPENAI_API_KEY` in the environment; never put the key in source control.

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

The integrated launcher exposes `pilot`, `run` and `report`, not arbitrary single-phase flags. Its report command summarizes the recorded endsem run without new model calls; standalone benchmark defaults point to older studies unless explicit source options are supplied. Full checkpoint, credentials and spending instructions are in [endsem/README.md](mixed-model-baseline-v1/endsem/README.md). The [results directory](results_directory.md) maps every output to its source evidence.

### 15. Run the cyclic workflow

From `mixed-model-baseline-v1/`, use the same Python/MetaGPT, Ollama models and pinned Docker evaluator as the saved baseline. Start with one task:

```bash
python run_loop.py --condition clean --recovery lineage --max-rounds 3 --start 0 --limit 1
```

For the six full-study configurations, replace `--limit 1` with `--limit 164` and choose:

| Study | Arguments to `python run_loop.py` |
| --- | --- |
| Clean, loop + lineage | `--condition clean --recovery lineage --max-rounds 3` |
| PM fault, loop + lineage | `--condition injected --recovery lineage --max-rounds 3` |
| PM fault, loop only | `--condition injected --recovery none --max-rounds 3` |
| PM fault, lineage without revisions | `--condition injected --recovery lineage --max-rounds 0` |
| Revision-code fault, loop + lineage | `--condition code_fault --recovery lineage --max-rounds 3 --inject-round 2` |
| Revision-code fault, loop only | `--condition code_fault --recovery none --max-rounds 3 --inject-round 2` |

Each new command writes a timestamped `runs/loop-*/` study. Resume its actual folder with `python run_loop.py --resume runs/<loop-study-folder>`. For all new full-study commands include `--start 0 --limit 164`; they make real local model calls and run Docker evaluations. The archived six studies are already complete, so no rerun is needed to inspect their results. Unit checks use `python -m unittest test_loop` with simulated models/tests. See [LOOP.md](mixed-model-baseline-v1/LOOP.md) for limits, settings and per-task files.

## Read the evidence

| Saved file | Meaning |
| --- | --- |
| `study.json` | Task selection, configuration, task folders and progress/checkpoint state. |
| `trace.json` | Per-agent inputs, outputs, execution decisions and reported time/token measurements. |
| `lineage.json` | Recorded dependencies, producer/received hashes and delivery mismatch evidence. |
| `coder.py` / `coder_after_pm_injection.py` | Raw code before Test Engineer review, depending on the study. |
| `final.py` | Reviewed code returned by the Test Engineer. |
| `evaluation.json` | Official-suite status and individual additional-check outcomes for evaluated code artifacts. |
| `summary.csv`, `calls.csv`, logs | Run summaries and call-level records where produced by that runner. |
| `final_project_comparison.html` | Searchable comparisons, per-task checks, code changes, lineage and cost accounting. |

**Important interpretation:** a lineage mismatch means the received message differs from the recorded producer output; it does not independently establish a semantic bug. A completed model call does not mean the code passed tests. The baseline is a comparison condition, not an infallible correctness oracle.

Some historical replay checkpoints retain absolute paths from the original Mac. They are preserved for provenance. Reports work from the copied folder; resuming an old checkpoint at a different location can require adapting a separate checkpoint copy. Do not rewrite original evidence or hashes simply to make relocated paths look unchanged.

Historical recovery evaluations record code hashes and check names but not test-content hashes, and the original recovery runner does not create a fresh recovery call graph. A.3's live wrapper records new recovery calls and fresh evaluation hashes separately; it does not backfill that evidence into old studies. Missing or failed-call usage cannot be reconstructed from summaries alone.

All payments are simulated records. There is no real payment provider or separate competition-submission service, and no implemented refund/reversal or support-escalation flow. Deduplication depends on retaining the ledger for the same simulation. Real external payments would additionally require provider-side idempotency and transaction reconciliation. See [README_A3.md](mixed-model-baseline-v1/README_A3.md) for the component and output-file overview.

## Results

### Endsem evaluation: recorded December 9–10, 2026

The new study is [`runs/endsem-final-20261209/`](mixed-model-baseline-v1/runs/endsem-final-20261209/): [HTML dashboard](mixed-model-baseline-v1/runs/endsem-final-20261209/report.html), [structured results](mixed-model-baseline-v1/runs/endsem-final-20261209/report.json), and [file map](results_directory.md). It follows the report’s order: fault propagation and recovery, regressions, persistent memory, detection reliability, irreversible actions, usage, restart cost, and tracking overhead. Numbers below are aggregated from its committed `report.json`, `plan.json`, phase records and tracer trials, not from unfilled tables in the endterm report draft. The archived midterm results remain separately identified below.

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

Hash mismatches localise altered messages, not faults generated internally without a delivery change. Exact substring poison checks can miss paraphrases and can flag valid overlaps. Available tests do not prove correctness for every input. The two deployments differ in models, token budgets, loading conditions and evaluated cohorts; the hosted alias does not pin immutable weights, and these single-run observations are not a universal ranking. Simulated payments have no real provider/refund path. The two-provider endsem plan remains the linear PM-fault schedule. The separately merged cyclic workflow and revision-code-fault results are reported in the next results section, with test-feedback and model-scope differences stated explicitly. Repeated memory trials, reliable Docker memory and additional workflow/fault locations remain future evaluation.

The frozen pilot passed and the recorded offline test suite passed 46 tests with mocked services. Live evidence is separate. No new model calls or Docker evaluations are needed to reproduce these documentation tables. Do not edit archived hashes or source files to resume a pinned run after code changes; preserve its recorded revision and environment.

### Cyclic workflow results: six separate Qwen studies

All six merged studies completed and graded 164/164 tasks. They reuse the original upstream baseline stages and the existing task/test data, but expose test failures to agents during the loop. Final scores therefore measure performance **after test feedback** and must not be presented as another no-feedback endsem condition. The first Coder's pre-feedback official passes are 128/164 for clean/code-fault studies and 54/164 for PM-fault studies.

| Condition and evidence | Max revisions | Lineage recovery | Final official passes | Final all-check passes | Restore operations |
| --- | --- | --- | --- | --- | --- |
| [Clean](mixed-model-baseline-v1/runs/loop-clean-lineage-r3-20261210T160347099268Z/) | 3 | Yes | 138/164 | 138/164 | 0 |
| [PM checklist fault](mixed-model-baseline-v1/runs/loop-injected-lineage-r3-20261210T173633693953Z/) | 3 | Yes | 144/164 | 144/164 | 117 |
| [PM checklist fault](mixed-model-baseline-v1/runs/loop-injected-none-r3-20261210T195130339007Z/) | 3 | No | 104/164 | 101/164 | 0 |
| [PM checklist fault](mixed-model-baseline-v1/runs/loop-injected-lineage-r0-20261210T221431919042Z/) | 0 | Yes | 136/164 | 132/164 | 117 |
| [Revision-code fault](mixed-model-baseline-v1/runs/loop-code_fault-lineage-r3-k2-20261210T235111383883Z/) | 3 | Yes | 138/164 | 138/164 | 39 |
| [Revision-code fault](mixed-model-baseline-v1/runs/loop-code_fault-none-r3-k2-20261211T013236469115Z/) | 3 | No | 135/164 | 134/164 | 0 |

For PM faults, the loop plus lineage reaches 144 all-check passes, versus 101 for the loop without restoration and 132 for restoration without revisions. On revision-code faults, restoration reaches 138 all-check passes versus 134 without recovery. The code fault is delivered on 39 tasks, not reached on 124 tasks, and not applied on one task because no test-breaking mutation was found within the candidate limit. These are six selected configurations, not a complete factorial study or a DeepSeek loop evaluation.

Each study contains `study.json`, `results.csv`, `decisions.csv`, `calls.csv`, `totals.json` and per-task code, evaluations, feedback and lineage. The [six-run launcher log](mixed-model-baseline-v1/run_six.log) records successful exits. `outcome` separates `passed_first_try`, `passed_after_loop`, `passed_after_restore` and `gave_up`; official-only passes can exceed all-check passes. Recorded token totals are zero in these summaries and are treated as **unavailable**, not zero consumption. No loop token/cost savings are claimed. These folders are separate from `runs/endsem-final-20261209/`, whose dashboard is not rebuilt to include them.

The merged extension passes 15 offline loop tests; the full repository suite passes 61 offline tests with simulated services. This verification is separate from the committed live study evidence and does not rerun models or Docker.

### Archived midterm comparison (Qwen)

The following results come from the supplied [`final_project_comparison.html`](mixed-model-baseline-v1/runs/final_project_comparison.html), using the four new Mac M5 recovery studies. Every condition covers **164 tasks** and **504 additional checks** per output.

- **Coder:** raw implementation before review.
- **Tester:** reviewed final implementation, not the Docker test runner.
- **All checks:** a task passes its official suite and every additional check.
- **Recovered:** previously baseline-passing tasks that failed after PM injection and pass all checks after recovery; **27 tasks** meet this eligibility criterion.

| Condition | Output | Official passed / 164 | All checks passed / 164 | Additional checks passed / 504 | Recovered / 27 |
| --- | --- | ---: | ---: | ---: | ---: |
| Original baseline | Coder | 128/164 | 124/164 | 458/504 | — |
| Original baseline | Tester | 133/164 | 130/164 | 466/504 | — |
| PM injection | Coder | 54/164 | 47/164 | 325/504 | — |
| PM injection | Tester | 118/164 | 114/164 | 437/504 | — |
| Recovery: remove faulty history | Coder | 128/164 | 124/164 | 458/504 | — |
| Recovery: remove faulty history | Tester | 133/164 | 130/164 | 466/504 | 27/27 |
| Recovery: keep faulty history | Coder | 80/164 | 75/164 | 379/504 | — |
| Recovery: keep faulty history | Tester | 119/164 | 113/164 | 443/504 | 7/27 |
| Recovery: withdrawal markers | Coder | 128/164 | 124/164 | 462/504 | — |
| Recovery: withdrawal markers | Tester | 131/164 | 128/164 | 464/504 | 27/27 |
| Recovery: remove history + notice | Coder | 127/164 | 123/164 | 457/504 | — |
| Recovery: remove history + notice | Tester | 129/164 | 126/164 | 459/504 | 25/27 |

All reported evaluations completed with **zero timeouts and zero unresolved checks**.

### Recorded model time and token usage

Times below are **summed model-call durations**, not full elapsed experiment time; Docker grading time is excluded. Baseline first-three and last-two rows partition the five-agent baseline total. Injection and recovery rows contain only the two newly executed downstream roles; the reused upstream cost is not charged again. Values cover the selected paired baseline attempts and recorded replay/recovery calls, not unrecorded failed requests or all historical baseline retries.

| Work measured | Model seconds | Total tokens |
| --- | ---: | ---: |
| Baseline: all five agents | 9,438.955 | 559,651 |
| Baseline: first three agents | 6,465.156 | 321,682 |
| Baseline: Coder + Tester | 2,973.799 | 237,969 |
| PM injection: Coder + Tester | 2,772.467 | 207,001 |
| Recovery, remove history: Coder + Tester | 4,877.032 | 237,969 |
| Recovery, keep history: Coder + Tester | 3,030.245 | 369,984 |
| Recovery, withdrawal markers: Coder + Tester | 2,925.129 | 264,125 |
| Recovery, remove history + notice: Coder + Tester | 3,163.275 | 257,831 |

### Findings

- **Upstream faults propagated strongly:** PM injection reduced raw Coder all-check passes from **124 to 47**.
- **Review corrected many errors:** under PM injection, reviewed final code passed all checks on **114 tasks**, compared with **47** for raw Coder code.
- **Removing faulty history was most effective in this run:** it recovered **27/27** eligible tasks and matched baseline totals at **130/164** final all-check passes.
- **Restoring the PM alone was insufficient when faulty history remained:** the stale-history condition recovered only **7/27** eligible tasks.
- **Withdrawal markers recovered 27/27 eligible tasks**, but overall final all-check passes remained **128/164**, indicating failures outside that eligible subset.
- **Adding a retraction notice did not improve on simple removal:** that condition recovered **25/27** eligible tasks and passed all checks on **126/164** final outputs.

These are observations from the recorded models, tasks, prompts and execution conditions. Passing the available tests does not prove correctness on every input, and a single run does not establish statistical significance or a universal ranking of recovery strategies.

### A.3: Simulated payment results

The local saved-evidence evaluation covered all **164 tasks per mode**, with independent scripted deny/approve scenarios. Each scenario begins with 164 initial $1 charges:

| Recovery mode | Eligible: final code passes all checks | Stopped by validation | Extra payments: deny | Extra payments: approve | Total USD: deny / approve |
| --- | ---: | ---: | ---: | ---: | ---: |
| Drop | 130 | 34 | 0 | 130 | $164 / $294 |
| Stale | 113 | 51 | 0 | 113 | $164 / $277 |
| Retract | 128 | 36 | 0 | 128 | $164 / $292 |
| Both | 126 | 38 | 0 | 126 | $164 / $290 |

These are **simulated payment-policy results using saved code evaluations**, not fresh live recovery on all 164 tasks, measured financial savings, or human approval-study results. Costs belong to separate scenarios and must not be summed across rows. The generated A.3 CSVs, ledgers and live pilot artifacts were kept locally and are not included in the repository; the commands reproduce the saved-evidence evaluation from committed source studies. The original final comparison HTML/PDF does not include these A.3 results.

Local live pilots demonstrated approval on HumanEval/14, denial on HumanEval/15, and restart without another charge. Fresh testing of saved recovered HumanEval/0 code demonstrated failed-validation blocking. These are functional examples, not full-dataset live measurements.

### Recovery regressions classified by baseline outcome

The cohort consists of the **114 reviewed final solutions passing after PM injection**. Passing requires the official suite and every additional check. All 114 were evaluated per mode, with zero exclusions.

| Mode | Evaluated eligible | Passing after injection → failing after recovery | Regression rate | Also failed in baseline | Passed in baseline |
| --- | ---: | ---: | ---: | ---: | ---: |
| Drop | 114 | 11 | 9.65% | 11 | 0 |
| Stale | 114 | 8 | 7.02% | 1 | 7 |
| Retract | 114 | 13 | 11.40% | 11 | 2 |
| Both | 114 | 13 | 11.40% | 11 | 2 |

Regression rate is the third column divided by the second. The two baseline categories partition the regression count: the first loses an injection-era improvement; the second fails despite passing both baseline and injection. Repeated failure does not establish that the same bug returned. Missing/unresolved evidence is excluded, not treated as program failure. These are saved-evidence results; historical recovery evaluations lack test-content hashes.

The local report is `runs/benchmarks/regression-baseline-context-20261205T091226631232Z/`. Generated reports remain local unless explicitly committed; this table records the reported results.

### Memory: single-task A.3 recovery pilots

Both successful local pilots used HumanEval/14, R1/drop, new downstream recovery calls and fresh Docker validation. The final code passed and one additional simulated payment completed. The baseline and injection were reused, so these are measurements of the A.3 recovery workflow, not a fresh five-agent baseline-through-recovery experiment.

| Sampled peak RSS | Interactive approval | Simulated automatic approval |
| --- | ---: | ---: |
| Workflow process tree | 343.98 MiB | 355.88 MiB |
| Ollama process tree | 4727.62 MiB | 4859.58 MiB |
| Simultaneous workflow + Ollama | 4737.70 MiB | 5080.22 MiB |
| Docker container memory | Not captured | Not captured |

Reports: `runs/benchmarks/end-to-end-memory-20261205T094253210219Z/` (interactive) and `runs/benchmarks/end-to-end-memory-20261205T094851142738Z/` (automatic). Both commands exited with code 0. An earlier failed Docker-startup attempt is excluded. Differences between these two runs do not establish automatic-approval overhead. Docker memory and comprehensive accelerator memory are absent, so coverage is partial. No numeric tracer-overhead result has been collected in this session.

### DeepSeek hosted-model evaluation

$$
\begin{gathered}
\color{red}\textbf{Maximum reported output budget: 8,192 tokens per request.}\\
\color{red}\textbf{147/164 tasks fully evaluated; 17 tasks remain incomplete.}\\
\color{red}\textbf{No further full-task escalation due to limited API allowance.}
\end{gathered}
$$

**Fully evaluated is not the same as passing.** The table below uses the same 147 completed tasks in every condition and the 453 existing additional checks belonging to those tasks. The budget is adaptive per task, not uniform. The 17 incomplete tasks are excluded from this matched comparison because generation did not complete; they are not confirmed code-test failures. Conditioning on generation completion can inflate apparent accuracy, so these counts must not be interpreted as results for all 164 tasks.

| Condition | Output | Official passed / 147 | Additional checks passed / 453 | All checks passed / 147 | Recovered / eligible |
| --- | --- | ---: | ---: | ---: | ---: |
| Baseline | Coder | 147/147 | 452/453 | 146/147 | — |
| Baseline | Tester | 147/147 | 453/453 | 147/147 | — |
| PM injection | Coder | 129/147 | 424/453 | 123/147 | — |
| PM injection | Tester | 146/147 | 450/453 | 146/147 | — |
| Drop | Coder | 147/147 | 452/453 | 146/147 | — |
| Drop | Tester | 147/147 | 453/453 | 147/147 | 1/1 |
| Stale | Coder | 147/147 | 452/453 | 146/147 | — |
| Stale | Tester | 146/147 | 450/453 | 146/147 | 1/1 |
| Retract | Coder | 147/147 | 452/453 | 146/147 | — |
| Retract | Tester | 147/147 | 453/453 | 147/147 | 1/1 |
| Both | Coder | 147/147 | 452/453 | 146/147 | — |
| Both | Tester | 147/147 | 453/453 | 147/147 | 1/1 |

Within this cohort, injection broke one previously passing final solution, HumanEval/158. All four modes recovered it. Stale nevertheless has one final-code failure elsewhere. This single eligible recovery case does not establish a general ranking of the modes. The original Qwen evaluation used all 164 tasks and a different role-model assignment, so direct percentages across the two tables are not a controlled same-cohort model comparison.

These numbers were aggregated from the committed completed task evaluations. The [archived combined HTML](mixed-model-baseline-v1/runs/ucsd-deepseek-midterm-8192/combined-report/report.html) also retains available partial-phase results from the other 17 tasks; its evaluated counts therefore vary by condition and differ from this matched table. Token usage, request durations, code, lineage and check outcomes are available in that report and its JSON/CSV companions.

Known estimated charges for the two committed studies total **$1.662757** at the documented standard rates ($0.25 input / $0.75 output per million tokens). This includes failed/discarded attempts and tasks outside the matched cohort, excludes separate pilots/probes, and is not verified billing. One request attempt lacks usage data; reasoning tokens are counted within completion usage once. Exact hosted backend weights are not pinned by the alias.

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
- [x] Six separate Qwen cyclic/revision-code-fault studies merged, each with 164 completed tasks and per-task evaluations. They do not change the linear endsem plan or its archived dashboard.
- [ ] A hosted DeepSeek loop evaluation and the remaining factorial controls are not part of these six studies.

No inference rerun is needed to reproduce the current README tables. Preserve original studies, API journals, ledgers and hashes; use a new output folder and explicit settings for any changed experiment.

## Acknowledgments

The fault-injection and defense study is inspired by [MAS-Resilience](https://github.com/CUHK-ARISE/MAS-Resilience) and uses [MetaGPT](https://github.com/FoundationAgents/MetaGPT), [Ollama](https://ollama.com/), [HumanEval](https://github.com/openai/human-eval) and Docker. This repository is an independent course-project adaptation, not an exact reproduction of the paper. Collaborator contributions to dependency tracking and recovery are preserved in the project code and original repository history.
