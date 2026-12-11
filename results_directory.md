# Results Directory

This index separates the new endsem evidence from the archived midterm and hosted studies. Paths are relative to the repository root. Start with the [project README](README.md#results) for findings, the [experiment README](mixed-model-baseline-v1/README.md#results) for evidence-backed tables, and the [endsem guide](mixed-model-baseline-v1/endsem/README.md) for execution.

## 1. Current endsem run

**Root:** [`mixed-model-baseline-v1/runs/endsem-final-20261209/`](mixed-model-baseline-v1/runs/endsem-final-20261209/).

The launcher finished processing. Qwen completed 5,084/5,084 phases and all 164 tasks. DeepSeek completed 4,610/5,084 phases, with 43 generation failures and 431 blocked phases; 136/164 tasks completed the entire schedule. There are 146 DeepSeek tasks with all six core conditions completed. Availability differs by condition, role and extension; none of these counts means every generated program passed.

### Reports, provenance and progress

| File | What it contains |
| --- | --- |
| [`report.html`](mixed-model-baseline-v1/runs/endsem-final-20261209/report.html) | Readable combined dashboard: progress, correctness, usage, regressions, A.1/A.3/A.4, resources, repeatability, restart comparison, failures and task artifacts. Download/open locally; GitHub does not render the dashboard directly. |
| [`report.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/report.json) | Structured results. Keys include `correctness`, `regressions`, `a1`, `a3`, `a4`, `calls`, `all_attempt_usage`, `resources`, `savings`, `determinism`, `tracer_allocations`, `per_agent_usage`, `failures` and `progress`. |
| [`plan.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/plan.json) | Selected tasks, extension cohort, repeats/trials, role settings, provider/package identities, machine, original Git revision, immutable Docker image ID and code/data/test hashes. |
| [`status.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/status.json) | Final launcher status, `finished_processing`; does not imply complete or passing outcomes for every phase. |
| [`pilot.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/pilot.json) | Pilot coverage across both deployments. It is an execution gate, not an accuracy score. |
| [`budget.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/budget.json) | Known-estimated-spend threshold and changes. This run used USD 10; it is not a provider-enforced cap. |
| [`offline-tests.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/offline-tests.json), [`offline-tests.log`](mixed-model-baseline-v1/runs/endsem-final-20261209/offline-tests.log) | Recorded 46-test offline verification using mocked services. Live evaluations are separate. |

### Macrobenchmark and functional results

| Result | Summary | Detailed evidence |
| --- | --- | --- |
| Baseline, injection and recovery correctness | [`correctness.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/correctness.csv) | Per-phase `evaluation.json`: Coder/final official suite and additional checks. CSV includes evaluated/planned counts and recovery eligibility. |
| Recovery regressions and baseline classification | [`regressions.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/regressions.csv) | `report.json` → `regressions`, including task IDs. Compare baseline, injection and recovery final-code evaluations. |
| A.1 clean/fault/harmless detection | [`a1.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/a1.csv) | One row per evaluated task/case/edit, alarm, new failures and classification. Use the endsem test-stable negative-control denominator when calculating FPR. |
| A.3 fresh validation, approve/deny and restart | [`a3.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/a3.csv) | `a3-<mode>/fresh_validation.json`, linked payment input and independent scenario ledgers/state exports. |
| A.4 persistent memory | [`a4.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/a4.csv) | `memory-faulty` memories and `memory-<mode>` request traces, lexical checks and final-code grades. |
| Per-phase tokens, request time, throughput and estimates | [`usage.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/usage.csv) | SDK request journals; `report.json` → `all_attempt_usage` gives whole-study totals, including unsuccessful attempts with usage. |
| Per-agent usage | [`per_agent_usage.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/per_agent_usage.csv) | Each row identifies model, task, phase and role. Raw SDK usage remains in `requests/`. |
| Selective recovery versus full restart | [`report.json`](mixed-model-baseline-v1/runs/endsem-final-20261209/report.json) → `savings` | Matched `drop` and `full-restart` request counts, tokens, request time, final grades and estimated API cost. No separate `savings.csv` is emitted by this launcher. |
| Sampled process memory | [`resources.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/resources.csv) | Each phase's `memory/*.json` contains raw RSS samples, Docker observations, monitoring errors and sampling duration. No positive Docker peak was captured; saved zeros are not evidence of zero usage. |
| Generation failures and blocked phases | [`failures.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/failures.csv) | Phase status/error plus raw request response, finish reason and token usage. Empty generation is distinct from a test failure. |

### Microbenchmark results

| Result | Summary | Detailed evidence |
| --- | --- | --- |
| Untracked/tracer/tracer+A.3 allocation controls | [`tracer_allocations.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/tracer_allocations.csv) | `<model>/task-NNN/tracer/allocation-results/results.json`: task-level medians, peak differences, graph size and three raw trials per control. This replay uses Drop recovery, not all four modes. |
| Per-stage allocation changes | Each tracer `results.json` → `stage_breakdown` | `tracer_stage_change_bytes`, `tracer_cumulative_extra_bytes` and corresponding `tracer_with_a3_*` fields. These are allocation contributions, not exclusive agent RAM. |
| Graph size, loading, affected traversal and suspect lookup | [`resources.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/resources.csv) | Phase `result.graph`: nodes, edges, model calls, PM-affected count and repeated-operation timings in seconds. |
| Instrumented helper time | [`resources.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/resources.csv) | `tracker_helper_seconds` per instrumented phase. The report sums helpers and aggregates graph latencies; it does not estimate causal total tracing slowdown. |
| Identical-input role repeatability | [`determinism.csv`](mixed-model-baseline-v1/runs/endsem-final-20261209/determinism.csv) | Three repeats per role/task when completed; distinct texts/AST shapes, matches to saved output and passing repeats. Candidate code, responses and grades are stored in each repeat phase. |

The standalone `benchmark_micro.py` also implements poison-scan latency, explicit savings percentages and wall-time comparisons on its selected source studies. They are not automatically aggregated into this endsem dashboard; do not invent missing values or relabel request time as elapsed time.

## 2. Task, phase and request layout

Within the current run root, `<model>` is `qwen` or `deepseek`. Task directories are zero-padded (`task-014`); the request journal uses an unpadded index (`14`).

```text
endsem-final-20261209/
├── qwen/ or deepseek/
│   └── task-NNN/
│       ├── baseline/
│       ├── injection/
│       ├── drop/ stale/ retract/ both/
│       ├── harmless-<edit>/
│       ├── a3-<mode>/
│       ├── tracer/
│       ├── memory-faulty/
│       ├── memory-<mode>/
│       ├── full-restart/
│       └── determinism-<role>-<repeat>/
└── requests/<model>/<index>/<phase>/<role>.json
```

Every attempted phase generally contains `phase.json`, `console.log`, `metagpt.log` and a `memory/` folder. Blocked phases may contain only `phase.json`. Generation failure can leave partial code, trace and grading evidence; do not assume that both outputs exist.

| Phase type | Artifact subfolder relative to the phase |
| --- | --- |
| Baseline, injection, harmless edit, full restart | `task-NNN/attempt-1/` |
| Four core recoveries, persistent-memory phases, determinism | `task-NNN/` |
| Tracer | `allocation-results/` |
| A.3 | `payment_input.json`, `fresh_validation.json`, `approve/`, `deny/` |

Generated artifacts include `coder.py` (or `coder_after_pm_injection.py`), `final.py`, `trace.json`, `lineage.json` and `evaluation.json`. Persistent faulty memory uses `faulty.json`; determinism uses `candidate.py` and `response.json`. Each A.3 scenario keeps `actions.sqlite3`, `state.json` and `restart.json`. Both the ledger and lineage are needed: one prevents duplicate operations, the other records dependencies.

### Concrete task-14 examples

- [Qwen injected trace](mixed-model-baseline-v1/runs/endsem-final-20261209/qwen/task-014/injection/task-014/attempt-1/trace.json).
- [Qwen Drop evaluation](mixed-model-baseline-v1/runs/endsem-final-20261209/qwen/task-014/drop/task-014/evaluation.json).
- [Qwen A.3 Drop fresh validation](mixed-model-baseline-v1/runs/endsem-final-20261209/qwen/task-014/a3-drop/fresh_validation.json).
- [Qwen A.3 approved state](mixed-model-baseline-v1/runs/endsem-final-20261209/qwen/task-014/a3-drop/approve/state.json).
- [Qwen persistent-memory Drop trace](mixed-model-baseline-v1/runs/endsem-final-20261209/qwen/task-014/memory-drop/task-014/trace.json).
- [Qwen tracer raw trials and stage breakdown](mixed-model-baseline-v1/runs/endsem-final-20261209/qwen/task-014/tracer/allocation-results/results.json).
- [DeepSeek baseline Coder request](mixed-model-baseline-v1/runs/endsem-final-20261209/requests/deepseek/14/baseline/coder.json).

## 3. Archived studies: keep their cohorts separate

| Study | Location and interpretation |
| --- | --- |
| Original midterm comparison | [`final_project_comparison.html`](mixed-model-baseline-v1/runs/final_project_comparison.html) and its JSON/CSV companions; all 164 Qwen tasks and all 504 additional checks per output. |
| Original baseline | [`baseline-20261030T082523974587Z/`](mixed-model-baseline-v1/runs/baseline-20261030T082523974587Z/). |
| Original paired PM injection | [`pm-replay-20261030T190256124954Z/`](mixed-model-baseline-v1/runs/pm-replay-20261030T190256124954Z/). |
| Four archived Mac recoveries | Paths in the [experiment evidence table](mixed-model-baseline-v1/README.md#studies-included-in-the-report); console output in [`recovery_m5_logs/`](mixed-model-baseline-v1/runs/recovery_m5_logs/). |
| Earlier DeepSeek original study | [`ucsd-deepseek-midterm/`](mixed-model-baseline-v1/runs/ucsd-deepseek-midterm/): study state, full API journal, task artifacts and generation failures. |
| Earlier DeepSeek adaptive continuation | [`ucsd-deepseek-midterm-8192/`](mixed-model-baseline-v1/runs/ucsd-deepseek-midterm-8192/): separate task-completion budget and evidence. |
| Earlier hosted combined report | [`combined-report/report.html`](mixed-model-baseline-v1/runs/ucsd-deepseek-midterm-8192/combined-report/report.html), `report.json`, `results.csv`, `usage.csv`, `adaptive_budget_sources.json`. The README's matched table uses 147 fully evaluated tasks; the HTML also retains partial evidence. This is not the new 136-task all-extension endsem cohort. |
| Separate all-Qwen downstream comparison | [`experiment/experiment-1/`](mixed-model-baseline-v1/experiment/experiment-1/); not part of the core six-condition endsem table. |
| Four-task historical archive | [`EVIDENCE_STATUS.md`](mixed-model-baseline-v1/runs/recovery-r1-20261205T074616072195Z/EVIDENCE_STATUS.md): incomplete grading evidence; do not count as verified results. |

Earlier local `runs/a3-*` pilots and `runs/benchmarks/` folders mentioned in historical README sections were not all committed. Their named historical paths are provenance notes, not promises that every clone contains them. The new endsem tree contains committed fresh A.3/benchmark evidence. The current endsem schedule remains linear; separate merged cyclic-workflow evidence is indexed below.

## 4. Merged cyclic-workflow studies

These are separate Qwen loop experiments, not additional phases in the two-provider endsem folder. Each of the six studies has 164 completed tasks. Agents see test feedback; only the Coder's code is graded, while the Test Engineer returns a diagnosis. See the [main README's loop results](README.md#cyclic-workflow-results-six-separate-qwen-studies) and [LOOP.md](mixed-model-baseline-v1/LOOP.md).

| Condition | Study directory |
| --- | --- |
| Clean; revisions=3; lineage=Yes | [`loop-clean-lineage-r3-20261210T160347099268Z/`](mixed-model-baseline-v1/runs/loop-clean-lineage-r3-20261210T160347099268Z/) |
| PM checklist fault; revisions=3; lineage=Yes | [`loop-injected-lineage-r3-20261210T173633693953Z/`](mixed-model-baseline-v1/runs/loop-injected-lineage-r3-20261210T173633693953Z/) |
| PM checklist fault; revisions=3; lineage=No | [`loop-injected-none-r3-20261210T195130339007Z/`](mixed-model-baseline-v1/runs/loop-injected-none-r3-20261210T195130339007Z/) |
| PM checklist fault; revisions=0; lineage=Yes | [`loop-injected-lineage-r0-20261210T221431919042Z/`](mixed-model-baseline-v1/runs/loop-injected-lineage-r0-20261210T221431919042Z/) |
| Revision-code fault; revisions=3; lineage=Yes | [`loop-code_fault-lineage-r3-k2-20261210T235111383883Z/`](mixed-model-baseline-v1/runs/loop-code_fault-lineage-r3-k2-20261210T235111383883Z/) |
| Revision-code fault; revisions=3; lineage=No | [`loop-code_fault-none-r3-k2-20261211T013236469115Z/`](mixed-model-baseline-v1/runs/loop-code_fault-none-r3-k2-20261211T013236469115Z/) |

Each directory includes `results.csv` (per-task outcomes and official grades), `totals.json` (aggregates), `decisions.csv`, `calls.csv` and `study.json`. Per-task `loop.json`, `tests/`, `calls/`, `final.py`, `evaluation.json`, `trace.json` and `lineage.json` preserve feedback, decisions and code. [run_six.log](mixed-model-baseline-v1/run_six.log) identifies every completed directory and exit code. Zero token totals are unavailable usage, not evidence of no consumption. Loop studies are not automatically combined into `endsem-final-20261209/report.html`.

## 5. View, rebuild and report

From `mixed-model-baseline-v1/`:

```bash
open runs/endsem-final-20261209/report.html
python endsem/run_endsem.py report --output runs/endsem-final-20261209
```

Report rebuilding reads saved evidence and makes no model or Docker calls. Do not rerun inference merely to inspect results. For a new experiment, follow the [run commands](README.md#run-the-project) and [endsem setup](mixed-model-baseline-v1/endsem/README.md), selecting a new output folder.

When writing tables, retain evaluated-task/check denominators, report generation failures and blocked phases, and identify whether numbers come from current endsem or historical evidence. Keep Python allocations distinct from RSS; memory components peak at different times. Treat API costs as estimates and Qwen as local compute. Preserve raw journals, source hashes and ledgers; never alter them to make a relocated checkpoint appear compatible.
