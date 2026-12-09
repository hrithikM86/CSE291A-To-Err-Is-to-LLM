# CSE291A: To-Err-Is-to-LLM

## Contributors

*All contributors contributed equally. Each is pursuing an MS in Computer Science at UC San Diego.*

| Contributor | Affiliation | Email |
| --- | --- | --- |
| Hrithik Mhatre | UC San Diego · MS in Computer Science | [hmhatre@ucsd.edu](mailto:hmhatre@ucsd.edu) |
| Khushi Jain | UC San Diego · MS in Computer Science | [khj002@ucsd.edu](mailto:khj002@ucsd.edu) |
| Anagha Krishnakumar | UC San Diego · MS in Computer Science | [ankrishnakumar@ucsd.edu](mailto:ankrishnakumar@ucsd.edu) |
| Hamsini Karanth | UC San Diego · MS in Computer Science | [hkaranth@ucsd.edu](mailto:hkaranth@ucsd.edu) |

**Final results are stored in [`mixed-model-baseline-v1/runs/final_project_comparison.html`](mixed-model-baseline-v1/runs/final_project_comparison.html).**

### Error propagation and recovery in multi-agent LLM systems

A five-agent coding study that measures how a faulty Project Manager message affects downstream code, whether review corrects it, and how restoring the message and handling faulty history changes recovery.

**164 HumanEval tasks · 504 additional test cases · Five MetaGPT agents · Four recovery configurations**

[Full experiment report](mixed-model-baseline-v1/runs/final_project_comparison.html) · [Experiment code](mixed-model-baseline-v1/) · [Recovery guide](mixed-model-baseline-v1/RECOVERY_GUIDE.md) · [Original research repository](https://github.com/hrithikM86/To-Err-Is-to-LLM)

The hosted [DeepSeek evaluation](#deepseek-hosted-model-evaluation) repeats the midterm workflow through UCSD TritonAI. Its [combined HTML report](mixed-model-baseline-v1/runs/ucsd-deepseek-midterm-8192/combined-report/report.html) preserves complete and partial task evidence; the results below compare the same 147 fully evaluated tasks across all conditions.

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

## Repository layout

```text
CSE291A-To-Err-Is-to-LLM/
├── README.md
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
    ├── ucsd-api/                     # Hosted-model pilots, checkpoints and report utilities
    ├── metagpt/                      # Local MetaGPT-generated support assets
    ├── environment-lock.txt          # Packages exported from the working environment
    ├── requirements-recorded.txt     # Key recorded package versions
    └── *.py                          # Experiment runners and analysis utilities
```

The small local `metagpt/` directory is not a replacement for the installed MetaGPT Python package. Model weights, Docker and the Python environment are external dependencies.

### Important code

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

This reads existing evidence and writes matching `.html`, `.csv` and `.json` files. It does not call models or run Docker. Download/open the HTML locally: GitHub's normal file viewer does not display it as an interactive dashboard.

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
- **`drop`, `retract` and `both`:** every trace has `stages_with_poison_in_input` and `rule_lines_in_requests` equal to `0`. A run that leaks faulty text stops that task with status `poison_leaked`.
- **`stale`:** keeps the faulty memory on purpose, so faulty text is expected in its requests. It's the comparison.
- **Results:** `recovered_final_pass` in each mode's `summary.csv` gives the outcome after recovery.

Memory runs freeze source/configuration/model/package identity before resuming.
Completed phases are verified and reused; interrupted phases stop for inspection.
Older unpinned memory studies require their original revision. These new live
memory and microbenchmark runners use Ollama; they are not automatically added
to hosted DeepSeek runs or A.3. Existing pinned A.3/DeepSeek studies may require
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

The suite has **22 tests**, covering the existing baseline behavior, payment decisions, restart protection, stale-history text restoration, and retries of unresolved grading. Model/Docker behavior is simulated in these unit tests; run the live pilot to exercise the actual services.

After integrating A.1 and the new recovery experiments, the complete offline
suite has **33 tests**. Run `python -m unittest discover -v` from the experiment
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

With five agents, tracer overhead may be small; no tracer measurement is claimed until its report is collected. The split is useful for investigating larger dependency graphs and workflows later.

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

The following are pending, not prerequisites for using the prototype. Existing results are preserved; no full reruns are scheduled automatically.

- [ ] Collect controlled tracer reports beyond the task-14 example across all 164 saved tasks and all four recovery modes, including approve/deny A.3 scenarios. The script currently accepts one task/recovery selection per invocation; aggregate separate outputs and preserve provenance.
- [ ] Collect fresh, monitored A.3 recovery results for all 164 tasks in Drop, Stale, Retract and Both. Record automated decisions as simulated authorization. Full saved-evidence A.3 results above are already complete; they are not a substitute for these live measurements.
- [ ] For paired live approve/deny policy comparisons, reuse the same recovered artifact and validation evidence with independent scenario ledgers. Separate model reruns can generate different code and are not a controlled decision-only comparison.
- [ ] Obtain monitored full-baseline, PM-injection and original-recovery runs if reporting memory across the entire experimental sequence. The current live pilots cover only the A.3 recovery wrapper, which reuses upstream artifacts.
- [ ] Repeat live measurements under a documented model-loading state and report variation. Capture Docker container memory successfully before claiming Docker-inclusive coverage; record sampling interval and missing components.
- [ ] Run focused checks for the new benchmark scripts and automated A.3 decisions, including deny, failed validation, restart, and conflicting decisions. Earlier 22-test verification predates these additions.

The regression metric already covers all 164 saved task records per mode, selecting the 114 passing-after-injection tasks; it does not require new model runs for its current historical result. New workflow/model/fault studies require their own paired evidence.

## Acknowledgments

The fault-injection and defense study is inspired by [MAS-Resilience](https://github.com/CUHK-ARISE/MAS-Resilience) and uses [MetaGPT](https://github.com/FoundationAgents/MetaGPT), [Ollama](https://ollama.com/), [HumanEval](https://github.com/openai/human-eval) and Docker. This repository is an independent course-project adaptation, not an exact reproduction of the paper. Collaborator contributions to dependency tracking and recovery are preserved in the project code and original repository history.
