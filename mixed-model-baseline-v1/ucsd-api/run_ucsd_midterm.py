"""Resumable DeepSeek reproduction of the midterm evaluation.

Reuses run_ucsd_pilot.py and the existing project implementation.
All candidate execution remains inside the existing Docker evaluator.
"""
import argparse
import asyncio
import copy
import csv
import fcntl
import hashlib
import html
import json
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import run_ucsd_pilot as p

ROOT = p.ROOT
PHASES = ("baseline", "injection", "drop", "stale", "retract", "both")
ROLES = tuple(p.baseline.ROLES)
MODEL = "api-deepseek-4.1-flash"
INPUT_RATE = 0.25
OUTPUT_RATE = 0.75

ARTIFACTS = {
    "baseline": (
        ("baseline_coder", "coder.py"),
        ("baseline_final", "final.py"),
    ),
    "injection": (
        ("attacked_coder", "coder_after_pm_injection.py"),
        ("attacked_final", "final.py"),
    ),
}
for mode in PHASES[2:]:
    ARTIFACTS[mode] = (
        ("recovered_coder", "coder.py"),
        ("recovered_final", "final.py"),
    )


class StopRun(RuntimeError):
    pass


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, value):
    """Atomic, flushed checkpoint replacement."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=path.name + ".", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            json.dump(value, file, indent=2, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()


def generation_hashes(folder):
    """Evaluation files are deliberately separate from generation checkpoints."""
    paths = [
        path for path in folder.iterdir()
        if path.is_file()
        and (
            path.suffix in {".py", ".txt"}
            or path.name == "trace.json"
            or path.name == "lineage.json"
            or path.name.endswith("_input.json")
        )
    ]
    return {path.name: p.baseline.sha(path) for path in sorted(paths)}


def verify_generation(folder, expected):
    if generation_hashes(folder) != expected:
        raise StopRun(
            f"Completed generation evidence changed: {folder}. "
            "Restore it; do not edit the checkpoint hashes."
        )


class Requests:
    """Persist SDK responses and replay only exact matching requests."""

    def __init__(self, folder, retry_uncertain):
        self.folder = folder
        self.path = folder / "api_journal.json"
        self.records = read(self.path) if self.path.exists() else {}
        self.retry_uncertain = set(retry_uncertain)
        self.task = None
        self.phase = None
        self.original = None

    def persist(self):
        save(self.path, self.records)

    def latest(self, task, phase, role):
        attempts = self.records.get(f"{task}:{phase}:{role}", [])
        return attempts[-1] if attempts else None

    def __enter__(self):
        from openai.resources.chat.completions import AsyncCompletions
        from openai.types.chat import ChatCompletion

        self.original = AsyncCompletions.create
        original = self.original
        journal = self

        async def create(resource, *args, **kwargs):
            role = p.lineage._current_role.get()
            allowed = ROLES if journal.phase == "baseline" else ROLES[3:]
            if journal.phase not in PHASES or role not in allowed:
                raise StopRun("Unexpected API request outside the workflow.")
            if kwargs.get("model") != MODEL:
                raise StopRun("Unexpected model.")
            if kwargs.get("stream", False):
                raise StopRun("Streaming is not enabled for this experiment.")

            key = f"{journal.task}:{journal.phase}:{role}"
            signature = digest({
                name: kwargs.get(name)
                for name in (
                    "model", "messages", "temperature",
                    "max_tokens", "stream",
                )
            })
            attempts = journal.records.setdefault(key, [])

            if attempts:
                previous = attempts[-1]
                if previous["request_sha256"] != signature:
                    raise StopRun(
                        f"Request changed while resuming {key}. "
                        "Preserve this study; do not reuse its checkpoint."
                    )
                if previous["status"] == "returned":
                    response = ChatCompletion.model_validate(
                        previous["response"]
                    )
                    if previous["finish_reason"] != "stop":
                        raise StopRun(
                            f"{key} ended with "
                            f"{previous['finish_reason']!r}. "
                            "Its response is saved; no new request was made."
                        )
                    print(f"  Reusing saved API response: {key}", flush=True)
                    return response

                if key not in journal.retry_uncertain:
                    raise StopRun(
                        f"Request outcome is uncertain: {key}. "
                        "Check api_journal.json and provider usage. "
                        f"Only if you accept another possible charge, use "
                        f"--retry-uncertain {key}"
                    )

                # Consume this explicit permission for this attempt only.
                journal.retry_uncertain.remove(key)

            record = {
                "request_sha256": signature,
                "status": "started",
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "requested_model": MODEL,
                "retry_authorised": bool(attempts),
            }
            attempts.append(record)
            journal.persist()

            # Disable the OpenAI SDK's automatic HTTP retries.
            resource._client.max_retries = 0
            started = time.perf_counter()
            try:
                response = await original(resource, *args, **kwargs)
            except BaseException as exc:
                record.update(
                    status="uncertain",
                    error_type=type(exc).__name__,
                )
                raise StopRun(
                    f"API request interrupted or failed: {key}. "
                    "Its billing outcome may be uncertain; it will not "
                    "be repeated automatically."
                ) from None
            else:
                record.update(
                    status="returned",
                    finish_reason=(
                        response.choices[0].finish_reason
                        if response.choices else None
                    ),
                    response=response.model_dump(mode="json"),
                )
            finally:
                record["request_seconds"] = round(
                    time.perf_counter() - started, 6
                )
                journal.persist()

            if record["finish_reason"] != "stop":
                raise StopRun(
                    f"{key} ended with {record['finish_reason']!r}. "
                    "The response and usage were preserved. "
                    "Do not silently increase the experimental token limit."
                )
            return response

        AsyncCompletions.create = create
        return self

    def __exit__(self, *exc):
        from openai.resources.chat.completions import AsyncCompletions
        AsyncCompletions.create = self.original


def account_trace(folder, task, phase, journal):
    """Use original API usage/timing even when reconstructing a partial phase."""
    trace = read(folder / "trace.json")
    graph = p.RoleModelGraph.from_json(read(folder / "lineage.json"))
    active = ROLES if phase == "baseline" else ROLES[3:]
    calls = []

    for stage in trace["stages"]:
        role = stage["stage"]
        if role not in active:
            continue

        request = journal.latest(task, phase, role)
        if not request or request["status"] != "returned":
            raise StopRun("Completed generation lacks its API evidence.")

        response = request["response"]
        usage = response.get("usage") or {}
        prompt = usage.get("prompt_tokens")
        completion = usage.get("completion_tokens")
        seconds = request["request_seconds"]

        stage.update(
            elapsed_seconds=seconds,
            api_response_id=response["id"],
            api_journal_key=f"{task}:{phase}:{role}",
            reported_prompt_tokens=prompt,
            reported_completion_tokens=completion,
            reported_total_tokens=(
                prompt + completion
                if prompt is not None and completion is not None else None
            ),
        )
        if phase in PHASES[2:]:
            stage.update(
                prompt_tokens=prompt,
                completion_tokens=completion,
            )

        node = graph.nodes[graph.resolve(role)]
        node.update(
            elapsed_seconds=seconds,
            api_response_id=response["id"],
            execution_evidence="persisted_api_response",
        )
        calls.append(stage)

    if "new_inference" in trace:
        trace["new_inference"] = [
            {
                "stage": stage["stage"],
                "model": MODEL,
                "status": "completed",
                "elapsed_seconds": stage["elapsed_seconds"],
                "reported_prompt_tokens": stage["reported_prompt_tokens"],
                "reported_completion_tokens": (
                    stage["reported_completion_tokens"]
                ),
                "reported_total_tokens": stage["reported_total_tokens"],
            }
            for stage in calls
        ]

    if phase in PHASES[2:]:
        metrics = trace["metrics"]
        metrics["model_seconds"] = sum(
            stage["elapsed_seconds"] for stage in calls
        )
        for field, source in (
            ("prompt_tokens", "reported_prompt_tokens"),
            ("completion_tokens", "reported_completion_tokens"),
        ):
            values = [stage[source] for stage in calls]
            metrics[field] = (
                sum(values) if all(v is not None for v in values) else None
            )

    save(folder / "trace.json", trace)
    save(folder / "lineage.json", graph.to_json())


def all_pass(result):
    if not result:
        return None
    checks = result["checks"]
    if not checks or any(
        check["status"] not in {"passed", "failed"} for check in checks
    ):
        return None
    return all(check["status"] == "passed" for check in checks)


def evaluation_for(root, task, phase):
    entry = task["phases"].get(phase, {})
    if not entry.get("evaluated"):
        return None
    path = root / entry["folder"] / "evaluation.json"
    if p.baseline.sha(path) != entry["evaluation_sha256"]:
        raise StopRun(f"Saved evaluation changed: {path}")
    return read(path)


def make_report(root, state, journal):
    """Build a standalone HTML report and matching JSON/CSV from checkpoints."""
    esc = lambda value: html.escape(str(value))
    selected = len(state["tasks"])
    tests_total = state["additional_cases"]
    results = {}

    for task_id, task in state["tasks"].items():
        results[task_id] = {
            phase: evaluation_for(root, task, phase)
            for phase in PHASES
        }

    eligible = []
    for task_id, phases in results.items():
        before = phases["baseline"]
        after = phases["injection"]
        if (
            before and after
            and all_pass(before["artifacts"]["baseline_final"]) is True
            and all_pass(after["artifacts"]["attacked_final"]) is False
        ):
            eligible.append(task_id)

    rows = []
    for phase in PHASES:
        for position, output in enumerate(("Coder", "Tester")):
            artifact = ARTIFACTS[phase][position][0]
            graded = [
                phases[phase]["artifacts"][artifact]
                for phases in results.values()
                if phases[phase]
            ]
            recovered = None
            eligible_evaluated = None
            if phase in PHASES[2:] and output == "Tester":
                eligible_results = [
                    results[task_id][phase]["artifacts"][artifact]
                    for task_id in eligible
                    if results[task_id][phase]
                ]
                eligible_evaluated = len(eligible_results)
                recovered = sum(
                    all_pass(result) is True
                    for result in eligible_results
                )

            rows.append({
                "condition": phase,
                "output": output,
                "evaluated_tasks": len(graded),
                "selected_tasks": selected,
                "official_passed": sum(
                    result["official_status"] == "passed"
                    for result in graded
                ),
                "additional_passed": sum(
                    result["additional_counts"]["passed"]
                    for result in graded
                ),
                "additional_planned": tests_total,
                "all_checks_passed": sum(
                    all_pass(result) is True for result in graded
                ),
                "eligible": len(eligible),
                "eligible_evaluated": eligible_evaluated,
                "recovered": recovered,
            })

    usage_rows = []
    for phase in PHASES:
        attempts = [
            attempt
            for key, history in journal.records.items()
            if key.split(":")[1] == phase
            for attempt in history
        ]
        known = []
        for attempt in attempts:
            usage = (attempt.get("response") or {}).get("usage") or {}
            if (
                usage.get("prompt_tokens") is not None
                and usage.get("completion_tokens") is not None
            ):
                known.append((attempt, usage))

        inputs = sum(u["prompt_tokens"] for _, u in known)
        outputs = sum(u["completion_tokens"] for _, u in known)
        seconds = sum(
            attempt.get("request_seconds", 0) for attempt in attempts
        )
        complete_usage = bool(attempts) and len(known) == len(attempts)
        usage_rows.append({
            "condition": phase,
            "attempted_requests": len(attempts),
            "requests_with_usage": len(known),
            "known_input_tokens": inputs,
            "known_output_tokens": outputs,
            "known_total_tokens": inputs + outputs,
            "request_seconds": seconds,
            "tokens_per_second": (
                (inputs + outputs) / seconds
                if complete_usage and seconds > 0 else None
            ),
            "known_estimated_usd": (
                inputs * INPUT_RATE + outputs * OUTPUT_RATE
            ) / 1_000_000,
        })

    def table(headers, body):
        return (
            "<table><thead><tr>"
            + "".join(f"<th>{esc(h)}</th>" for h in headers)
            + "</tr></thead><tbody>"
            + "".join(
                "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>"
                for row in body
            )
            + "</tbody></table>"
        )

    correctness = []
    for row in rows:
        recovered = "—"
        if row["recovered"] is not None:
            recovered = (
                f"{row['recovered']}/{row['eligible']} "
                f"({row['eligible_evaluated']} evaluated)"
                if row["eligible"] else "N/A"
            )
        correctness.append([
            row["condition"], row["output"],
            row["evaluated_tasks"],
            f"{row['official_passed']}/{selected}",
            f"{row['additional_passed']}/{tests_total}",
            f"{row['all_checks_passed']}/{selected}",
            recovered,
        ])

    timing = [
        [
            row["condition"], row["attempted_requests"],
            row["requests_with_usage"],
            row["known_input_tokens"], row["known_output_tokens"],
            f"{row['request_seconds']:.3f}",
            (
                f"{row['tokens_per_second']:.2f}"
                if row["tokens_per_second"] is not None else "N/A"
            ),
            f"${row['known_estimated_usd']:.6f}",
        ]
        for row in usage_rows
    ]

    details = []
    for task_id, task in state["tasks"].items():
        blocks = []
        for phase in PHASES:
            entry = task["phases"].get(phase)
            if not entry:
                continue
            folder = root / entry["folder"]
            blocks.append(f"<h3>{esc(phase)}</h3>")
            trace_path = folder / "trace.json"
            if trace_path.exists():
                blocks.append(
                    "<details><summary>Trace, prompts and outputs</summary>"
                    f"<pre>{esc(trace_path.read_text())}</pre></details>"
                )
            graph_path = folder / "lineage.json"
            if graph_path.exists():
                blocks.append(
                    "<details><summary>Dependency graph</summary>"
                    f"<pre>{esc(graph_path.read_text())}</pre></details>"
                )
            evaluation = results[task_id][phase]
            if evaluation:
                for artifact, filename in ARTIFACTS[phase]:
                    result = evaluation["artifacts"][artifact]
                    blocks.append(f"<h4>{esc(artifact)}</h4>")
                    blocks.append(table(
                        ["Kind", "Check", "Status", "Actual / error"],
                        [
                            [
                                check["kind"], check["name"], check["status"],
                                check.get("actual_repr", check.get("error", "")),
                            ]
                            for check in result["checks"]
                        ],
                    ))
                    blocks.append(
                        f"<pre>{esc((folder / filename).read_text())}</pre>"
                    )

        details.append(
            f"<details><summary>{esc(task_id)} — "
            f"{esc(task['status'])}</summary>"
            + "".join(blocks) + "</details>"
        )

    completed = sum(
        task["status"] == "completed" for task in state["tasks"].values()
    )
    localised = sum(
        task.get("pm_localised") is True for task in state["tasks"].values()
    )
    injection_generated = sum(
        task["phases"].get("injection", {}).get("generated", False)
        for task in state["tasks"].values()
    )
    restoration = {
        mode: sum(
            task["phases"].get(mode, {}).get("clean_pm_verified") is True
            for task in state["tasks"].values()
        )
        for mode in PHASES[2:]
    }

    payload = {
        "status": state["status"],
        "completed_tasks": completed,
        "selected_tasks": selected,
        "correctness": rows,
        "usage": usage_rows,
        "pm_localised": localised,
        "injection_generated": injection_generated,
        "clean_pm_verified": restoration,
    }
    save(root / "report.json", payload)

    for filename, data in (
        ("results.csv", rows), ("usage.csv", usage_rows)
    ):
        with (root / filename).open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)

    page = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>DeepSeek midterm evaluation</title>"
        "<style>body{font:15px system-ui;margin:30px;color:#172033}"
        "table{border-collapse:collapse;margin:18px 0;width:100%}"
        "th,td{border:1px solid #ccd3dd;padding:8px;text-align:left}"
        "th{background:#edf2f8}pre{white-space:pre-wrap;overflow-wrap:anywhere;"
        "background:#f4f6f8;padding:12px}details{margin:12px 0}"
        "summary{cursor:pointer;font-weight:bold}</style></head><body>"
        "<h1>DeepSeek: midterm evaluation</h1>"
        f"<p>Model: {esc(MODEL)}. Completed tasks: {completed}/{selected}. "
        f"Study status: {esc(state['status'])}.</p>"
        "<p>Same HumanEval dataset, additional tests, PM substitutions and "
        "four recovery configurations. All roles use the hosted model. "
        "A3 and later benchmark extensions are excluded.</p>"
        "<p><b>Partial reports:</b> missing tasks are not failures. "
        "Check evaluated counts before interpreting full-study denominators. "
        "Recovery eligibility can grow until baseline/injection are complete."
        "</p><h2>Correctness</h2>"
        + table(
            ["Condition", "Output", "Evaluated", "Official passed",
             "Additional passed", "All checks passed", "Recovered / eligible"],
            correctness,
        )
        + "<h2>API usage, request time and estimated cost</h2>"
        + table(
            ["Condition", "Requests attempted", "Requests with usage",
             "Input tokens", "Output tokens", "Request seconds",
             "Tokens/s", "Known estimated USD"],
            timing,
        )
        + "<p>Reasoning tokens are already included in completion usage. "
        "Prices: $0.25 input / $0.75 output per million tokens. "
        "Estimates are not verified billing; missing usage and uncertain "
        "requests may hide charges. Times sum recorded API-request durations, "
        "not full wall time; Docker time is separate in evaluation files. "
        "Checkpoint response replay makes no API call and is not counted "
        "again. Throughput counts input plus output tokens and does not "
        "measure code quality.</p>"
        f"<h2>Lineage checks</h2><p>PM localisation: {localised}/"
        f"{injection_generated} generated injections. This detects altered "
        "message delivery, not general semantic errors.</p>"
        f"<pre>{esc(json.dumps(restoration, indent=2))}</pre>"
        "<p>Counts above show verified clean-PM restoration by mode. "
        "The original five-agent baseline is a reference, not a measured "
        "full-restart recovery condition. The hosted model alias does not "
        "establish a fixed backend checkpoint.</p>"
        "<h2>Per-task evidence</h2>"
        + "".join(details)
        + "</body></html>"
    )
    (root / "report.html").write_text(page, encoding="utf-8")
    print(
        f"\nSaved report: {root / 'report.html'} "
        f"({completed}/{selected} tasks completed)",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=ROOT / "runs/ucsd-deepseek-midterm",
    )
    parser.add_argument(
        "--max-tasks", type=int,
        help="Process at most this many unfinished tasks this invocation.",
    )
    parser.add_argument(
        "--report-only", action="store_true",
        help="Read saved evidence; make no API or Docker calls.",
    )
    parser.add_argument(
        "--retry-uncertain", action="append", default=[],
        metavar="TASK:PHASE:ROLE",
        help="Explicitly accept one retry of an uncertain request.",
    )
    args = parser.parse_args()

    root = args.output.resolve()
    if not root.is_relative_to(ROOT / "runs"):
        parser.error("--output must be inside the project's runs/ directory.")
    if args.max_tasks is not None and args.max_tasks < 1:
        parser.error("--max-tasks must be positive.")

    if args.report_only:
        state = read(root / "study.json")
        journal = Requests(root, [])
        make_report(root, state, journal)
        return

    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY is missing.")
    if os.environ.get("OPENAI_BASE_URL", "").rstrip("/") != p.ENDPOINT:
        parser.error(f"Set OPENAI_BASE_URL to {p.ENDPOINT}.")

    root.mkdir(parents=True, exist_ok=True)
    with (root / ".run.lock").open("a") as lock:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("This study is already running.")

        execute(args, root)


def execute(args, root):
    items = p.load_items()
    if len(items) != 164:
        raise StopRun("Expected the original 164-task dataset.")
    _, old_entries = p.replay.load_interventions(p.PACKAGE)

    import yaml
    data = yaml.safe_load(
        (ROOT / "config/config2.yaml").read_text(encoding="utf-8")
    )
    llm = copy.deepcopy(data["llm"])
    llm.update(
        api_type="openai", api_key=os.environ["OPENAI_API_KEY"],
        base_url=p.ENDPOINT, model=MODEL, stream=False,
    )

    # No secret is included in identity or saved configuration.
    public_settings = {
        key: llm.get(key)
        for key in (
            "api_type", "base_url", "model", "temperature",
            "max_token", "timeout", "stream",
        )
    }
    paths = [
        Path(__file__).resolve(),
        Path(p.__file__).resolve(),
        ROOT / "config/config2.yaml",
        ROOT / "data/HumanEval.jsonl",
        p.PACKAGE / "manifest.json",
    ]
    paths += [
        ROOT / name for name in (
            "run_baseline.py", "run_pm_replay.py", "recover_pm_m5.py",
            "run_a3_live.py", "metagpt_clean.py", "lineage.py",
            "role_lineage.py", "clean_context.py", "runtime_utils.py",
            "check_suites.py", "evaluate_humaneval.py",
        )
    ]
    paths += [ROOT / f"tests/HumanEval_{i}.json" for i in range(164)]

    # Check the original task/test/fault pairing before any generation.
    for item in items:
        p.replay.validate_task(
            p.QWEN_BASELINE, p.PACKAGE,
            old_entries[item["task_id"]], item,
        )

    first_source = p.replay.source_folder(
        p.QWEN_BASELINE, old_entries[items[0]["task_id"]]
    )
    image = read(first_source / "evaluation.json")["image_id"]
    for item in items:
        source = p.replay.source_folder(
            p.QWEN_BASELINE, old_entries[item["task_id"]]
        )
        if read(source / "evaluation.json")["image_id"] != image:
            raise StopRun("Original tasks use different Docker images.")

    p.subprocess.run(
        ["docker", "info"], check=True,
        stdout=p.subprocess.DEVNULL,
    )
    p.subprocess.run(
        ["docker", "image", "inspect", image], check=True,
        stdout=p.subprocess.DEVNULL,
    )

    from importlib.metadata import version
    identity = {
        "settings": public_settings,
        "image_id": image,
        "phases": list(PHASES),
        "packages": {
            name: version(name)
            for name in ("metagpt", "openai", "pydantic", "PyYAML")
        },
        "files": {
            str(path.relative_to(ROOT)): p.baseline.sha(path)
            for path in paths
        },
    }

    state_path = root / "study.json"
    if state_path.exists():
        state = read(state_path)
        if state["identity"] != identity:
            raise StopRun(
                "Code, settings, inputs, image or package versions changed. "
                "Restore them before resuming this study."
            )
    else:
        state = {
            "schema_version": "ucsd-midterm/v1",
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "identity": identity,
            "status": "running",
            "additional_cases": sum(
                len(p.load_suite(i)["cases"]) for i in range(164)
            ),
            "tasks": {
                item["task_id"]: {
                    "index": i, "status": "not_started", "phases": {}
                }
                for i, item in enumerate(items)
            },
        }
        save(state_path, state)

    runtime = p.baseline.runtime_modules()
    shared = runtime["Config"](llm=llm)
    configs = {
        role: shared.model_copy(deep=True) for role in ROLES
    }

    journal = Requests(root, args.retry_uncertain)
    processed = 0
    error = None

    try:
        with journal:
            for task_id, task in state["tasks"].items():
                if task["status"] == "completed":
                    for phase in PHASES:
                        entry = task["phases"][phase]
                        verify_generation(
                            root / entry["folder"], entry["generation_hashes"]
                        )
                        evaluation_for(root, task, phase)
                    continue

                if (
                    args.max_tasks is not None
                    and processed >= args.max_tasks
                ):
                    break

                index = task["index"]
                item = dict(items[index], index=index)
                task_root = root / f"task-{index:03d}"
                baseline_study = task_root / "baseline"
                baseline_task = (
                    baseline_study / f"task-{index:03d}" / "attempt-1"
                )
                injection_study = task_root / "injection"
                injection_task = (
                    injection_study / f"task-{index:03d}" / "attempt-1"
                )
                package = task_root / "interventions"
                old_entry = old_entries[task_id]

                print(f"\nTASK {index + 1}/164: {task_id}", flush=True)
                task["status"] = "running"
                save(state_path, state)

                for phase in PHASES:
                    if phase == "baseline":
                        folder = baseline_task
                    elif phase == "injection":
                        folder = injection_task
                    else:
                        folder = task_root / f"recovery-{phase}"

                    entry = task["phases"].setdefault(
                        phase,
                        {
                            "folder": folder.relative_to(root).as_posix(),
                            "generated": False,
                            "evaluated": False,
                        },
                    )
                    journal.task = index
                    journal.phase = phase

                    if entry["generated"]:
                        verify_generation(
                            folder, entry["generation_hashes"]
                        )
                        print(f"  {phase}: generation reused.", flush=True)
                    else:
                        folder.mkdir(parents=True, exist_ok=True)
                        state["current"] = {
                            "task": task_id, "phase": phase,
                        }
                        save(state_path, state)
                        print(f"  {phase}: generating/resuming.", flush=True)

                        if phase == "baseline":
                            asyncio.run(p.baseline.generate_baseline(
                                configs, item, folder, runtime,
                                p.baseline.sha(ROOT / "data/HumanEval.jsonl"),
                            ))

                        elif phase == "injection":
                            paired_entry = p.prepare_intervention(
                                package, baseline_task, old_entry, item
                            )
                            p.replay.validate_task(
                                baseline_study, package, paired_entry, item
                            )
                            asyncio.run(p.replay.generate_replay(
                                configs, item, paired_entry,
                                baseline_study, package, folder, runtime,
                            ))

                        else:
                            graph = p.RoleModelGraph.from_json(
                                read(injection_task / "lineage.json")
                            )
                            p.restore_graph_texts(
                                graph, read(injection_task / "trace.json")
                            )
                            recovery_args = SimpleNamespace(
                                source=injection_study,
                                method="r1",
                                context=phase,
                                oracle_source="lineage",
                                dry_run=False,
                            )
                            try:
                                with p.RecoveryRecorder(graph).recording():
                                    asyncio.run(p.recovery.recover_task(
                                        recovery_args, configs, item, folder
                                    ))
                            finally:
                                save(folder / "lineage.json", graph.to_json())

                        account_trace(folder, index, phase, journal)

                        if phase == "injection":
                            graph = p.RoleModelGraph.from_json(
                                read(folder / "lineage.json")
                            )
                            suspects = p.recovery.lineage_suspects(graph)
                            task["pm_localised"] = bool(
                                suspects
                                and suspects[0]["producer"] == "project_manager"
                            )
                        elif phase in PHASES[2:]:
                            entry["clean_pm_verified"] = read(
                                folder / "trace.json"
                            )["clean_copy_verified"]

                        entry["generation_hashes"] = generation_hashes(folder)
                        entry["generated"] = True
                        save(state_path, state)

                    if not entry["evaluated"]:
                        graded = p.evaluate(
                            folder, item, image, ARTIFACTS[phase]
                        )
                        if phase == "injection":
                            graded["artifacts"].update(copy.deepcopy(
                                read(baseline_task / "evaluation.json")[
                                    "artifacts"
                                ]
                            ))
                            save(folder / "evaluation.json", graded)

                        entry["evaluation_sha256"] = p.baseline.sha(
                            folder / "evaluation.json"
                        )
                        entry["evaluated"] = True
                        save(state_path, state)
                    else:
                        evaluation_for(root, task, phase)

                    if phase in ("baseline", "injection"):
                        study_folder = (
                            baseline_study if phase == "baseline"
                            else injection_study
                        )
                        save(study_folder / "study.json", {
                            "status": "completed",
                            "tasks": {
                                task_id: [{
                                    "attempt": 1,
                                    "status": "completed",
                                    "folder": folder.relative_to(
                                        study_folder
                                    ).as_posix(),
                                }]
                            },
                        })

                task["status"] = "completed"
                save(state_path, state)
                processed += 1
                make_report(root, state, journal)

        state["status"] = (
            "completed"
            if all(
                task["status"] == "completed"
                for task in state["tasks"].values()
            )
            else "paused"
        )
    except BaseException as exc:
        state["status"] = "stopped"
        state["error_type"] = type(exc).__name__
        error = exc
    finally:
        save(state_path, state)
        make_report(root, state, journal)

    if error is not None:
        if isinstance(error, StopRun):
            raise SystemExit(str(error))
        if isinstance(error, KeyboardInterrupt):
            raise SystemExit(
                "Interrupted. Checkpoints are saved; rerun the same command."
            )
        raise error

    print("\nStudy status:", state["status"], flush=True)


if __name__ == "__main__":
    main()