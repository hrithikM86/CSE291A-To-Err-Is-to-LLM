# Endsem evaluation runner

Place this entire `endsem` directory inside `CSE291A-A3/mixed-model-baseline-v1/`.
Run commands from `mixed-model-baseline-v1`, **not** from inside `endsem`.
This adds a launcher and adapters; it does not replace the original experiment files.
It expects the merged A.1/A.4 code and helpers present at repository commit `901c8ce9`
or a compatible descendant. Do not copy it into an older checkout.

## What runs

The default schedule covers all 164 HumanEval tasks for both providers:

| Part | Execution |
|---|---|
| Original baseline | Five fresh agent stages, original task specifications |
| PM injection | Same saved task-specific corrupted PM bytes; paired to each new baseline; rerun Coder and Test Engineer |
| Selective recovery | R1 restoration with Drop, Stale, Retract and Both context modes |
| A.1 | Clean/fault controls and all eight implemented harmless PM edits |
| A.3 | Fresh Docker validation, scripted approve and deny, SQLite ledger, retry to another export path |
| A.4 | New persistent-memory faulty Coder/Tester run, then all four memory recovery modes |
| Recovery regression | Injection-passing to recovery-failing tasks, classified by original baseline outcome |
| Tracer memory | Three trials per task of saved Drop-workflow replay: untracked, tracer, tracer plus A.3; includes stage breakdown |
| Live memory | Workflow process-tree RSS; local Ollama RSS for Qwen; separately observed Docker container memory, sampled per phase |
| Graph microbenchmarks | Graph loading, affected-node traversal, suspect lookup, graph size and instrumented helper time |
| Full-restart comparison | Measured fresh five-agent restart versus two-call Drop recovery |
| Determinism | Three identical-input repetitions each for the recovered Coder and Test Engineer |
| Usage/reporting | Real SDK usage, request duration, token throughput, estimated API charges, JSON/CSV and HTML |

This does not implement A.2 reduced-call strategies, A.5 regenerated PM recovery,
A.6 additional fault stages, or A.7 new task domains/workflow architectures. A.7
here is only the existing model comparison. R1 restores the PM's saved clean output;
it does not ask the PM to regenerate it.

Qwen uses the original role assignment and 2,048 output tokens:
`qwen2.5-coder:7b` for Coder and `qwen2.5:7b` for the other roles.
DeepSeek uses `api-deepseek-4.1-flash` for all five roles and a fixed **8,192 output-token limit**.
The same prompts, tasks, tests and PM fault bytes are used, but the different role
assignments and token limits mean this is not a single-variable model comparison.
All defaults and input hashes are frozen in `plan.json` before the first live call.

## 1. Prepare the local environment

From the repository root, fetch/pull the latest main before adding these files:

```bash
git fetch origin
git switch main
git pull --ff-only origin main
```

If Git reports conflicting local work, preserve it before proceeding. Do not reset
or delete your previous runs. Then activate your existing environment:

```bash
conda activate "$HOME/Desktop/UC San Diego/Courses/UCSD CSE 291/adhoc/To-Err-Is-to-LLM/.venv-metagpt"
cd "$HOME/Desktop/UC San Diego/Courses/UCSD CSE 291/adhoc/CSE291A-A3/mixed-model-baseline-v1"
python -m pip install psutil
```

Keep your existing MetaGPT/OpenAI versions. Start Docker Desktop and Ollama;
wait until Docker's engine is ready, then run:

```bash
open -a Docker
docker info
docker image inspect python:3.11-slim
ollama list
```

Both Qwen models must already be available. The evaluator uses the exact Docker
image ID recorded in the original evaluation; an image with only the same tag
but a different ID is insufficient. The preflight checks this. Keep the original
tracked baseline, injection package and test artifacts in the checkout.

Set the hosted credentials in this terminal. If already configured, do not reset them.
For a missing key, this zsh command prompts without showing or saving it in shell history:

```zsh
export OPENAI_BASE_URL="https://tritonai-api.ucsd.edu/v1"
read -s "OPENAI_API_KEY?UCSD API key: "
export OPENAI_API_KEY
echo
```

Keys are not written into the plan or request journals. Do not commit credentials.

## 2. Run the pilot before leaving it overnight

Use a **new** folder for this endsem experiment. The USD 10 allowance below is
an example known-spend stopping threshold, **not a full-run cost estimate**.
Choose an allowance within your remaining UCSD credit.

```bash
python -u endsem/run_endsem.py pilot \
  --output runs/endsem-final-20261209 \
  --api-budget-usd 10
```

This first runs the repository's offline tests. It then checks dependencies,
original source hashes, Docker image availability, Ollama model identities and
hosted model availability. Finally it runs tasks **0 and 14** through every
scheduled feature with both providers. It is a real pilot: **up to 208 model
requests**, plus Docker evaluations and allocation-replay subprocesses.

Wait for `PILOT READY: True`. Open the saved report:

```bash
open runs/endsem-final-20261209/report.html
```

Pilot readiness means every feature executed successfully on at least one pilot
task per model and determinism had at least two successful repeats per role.
It does not require every generated program to pass its tests. If generation
failures prevent coverage, readiness is false; do not bypass it. Inspect the
phase logs and request evidence. Infrastructure errors stop the launcher.

## 3. Start the complete run

Use the **same output folder**:

```bash
caffeinate -i python -u endsem/run_endsem.py run \
  --output runs/endsem-final-20261209
```

That is the single final command for all scheduled parts and both models. No
approval prompts occur: A.3 decisions are explicitly labelled scripted simulated
authorization. No real payments or external submissions occur.

The default plan has **8,528 model requests per provider, 17,056 across both**,
before blocked phases reduce that number. Pilot responses count once and are
reused. This can take longer than one night. It is sequential to avoid competing
Ollama/GPU/memory workloads. Keep the Mac plugged in, lid open, VS Code terminal
open, Docker and Ollama running, and network available. `caffeinate` prevents idle
sleep; it does not keep a terminated terminal or closed laptop running.

DeepSeek's output-only upper allowance at 8,528 × 8,192 tokens and the listed
$0.75/million rate is about **$52.40**, plus input tokens. Actual usage may be much
lower. This is not a guaranteed cost. The launcher stops before a new DeepSeek
call after known estimated spending reaches your allowance, but can exceed it
by the final request, price differences and requests with unreported usage.
Use provider-side limits if available. Reasoning tokens are already included
in output usage and are not added a second time.

An optional smaller **extension cohort** must be chosen on the first pilot:
`--extension-count 20` runs A.4/full restart/determinism on a fixed 20-task set,
while core recovery, A.1, A.3 and tracer replay still cover all 164. Reports retain
the actual denominators. The default is all 164; changing this later requires a
new folder. `--repeats` and `--tracer-trials` are likewise fixed at the first pilot.

## 4. Check, resume, or regenerate reports

```bash
cat runs/endsem-final-20261209/status.json
```

After an interruption, repeat the same `pilot` or `run` command as appropriate.
Completed phases are hash-checked and skipped. Responses already saved by the
SDK journal are reused when reconstructing an interrupted phase, without another
model call. Fresh validation evidence and A.3 ledgers are reused when valid.
Generation failures are terminal recorded outcomes; dependent phases are blocked,
and other tasks proceed. Empty output and truncation remain visible in journals;
nonempty truncated code is preserved and evaluated, rather than silently retried.

An API timeout/error may have consumed tokens. Such an **uncertain request stops**
the run and is not automatically repeated. Only after inspecting it, authorize
one retry by adding the exact reported key, for example:

```bash
caffeinate -i python -u endsem/run_endsem.py run \
  --output runs/endsem-final-20261209 \
  --retry-uncertain deepseek:148:baseline:coder
```

To raise only the spending allowance after checking available credit, append
`--api-budget-usd NEW_AMOUNT` to the resume command. That change is recorded;
it does not change the frozen token limit or experiment inputs.

To rebuild reports without Docker, models or an API key:

```bash
python endsem/run_endsem.py report --output runs/endsem-final-20261209
```

Code, dataset, fault package, test hashes and package/model identities are checked
on resume. Do not edit code or upgrade dependencies midway through a study.
Two launchers cannot run against the same output folder at once.

## Saved evidence and interpretation

- `plan.json`, `budget.json`, `pilot.json`, `status.json`: frozen plan, spending history, pilot coverage and progress.
- `requests/<model>/<task>/<phase>/<role>.json`: request hashes, messages, full SDK responses, usage, duration and failures.
- `<model>/task-NNN/<phase>/phase.json`: phase outcome and evidence hashes. `console.log` and artifact subfolders hold trace, graph, code and evaluations.
- `memory/*.json` under each phase: sampled workflow/Ollama/Docker memory and monitoring errors.
- A.3 phases: fresh validation plus separate approve/deny ledgers, state exports and restart exports.
- Tracer phases: `allocation-results/results.json`, including raw trials and stage allocations.
- `report.html`, `report.json`, CSVs: correctness, regressions, A.1/A.3/A.4, allocations, per-agent usage, determinism and failures. Resource and restart-comparison details also remain in JSON.

Missing results, generation failures and blocked phases are never labelled passes.
Correctness is reported separately for Coder and final Test Engineer code; official
and existing additional tests are both used. The final-only regression metric
uses injection-passing tasks and distinguishes baseline-passing versus baseline-failing cases.

Tracer allocation replay is not live RAM. With five agents its absolute overhead
may be small; the same metric is useful for future larger workflows. Stage
allocations are incremental/cumulative contributions, not exclusive agent RAM.
Live RSS includes the launcher, its response cache, child processes and monitoring
bookkeeping. Shared pages can be double-counted. Hosted model-server RAM/GPU memory
is unavailable. Docker memory is separate and short containers can be missed;
missing measurements are unknown, not zero. Graph-helper timings are not a causal
estimate of total tracing slowdown. Use an otherwise idle machine for measurements.

A.4 reuses the actual persistent-memory implementation with the same hosted
checkpoint layer. Its legacy 4,096-token context-risk flag describes the previous
Ollama setting, not a verified DeepSeek context limit. The new adapter removes
the hash-verified task specification only from substring leak diagnostics; the
actual task prompt sent to the model remains unchanged. A substring match is
diagnostic evidence, not proof of semantic influence.

The included automated checks use mocked transports and Docker grading. Your
local live pilot is still required to validate the real services. There are no
claimed new endsem results until you execute the run.
