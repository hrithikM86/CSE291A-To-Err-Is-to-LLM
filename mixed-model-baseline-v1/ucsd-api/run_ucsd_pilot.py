"""Single-task UCSD hosted-model pilot using the existing experiment functions.

No original experiment files are modified.
Credentials are read from environment variables and are not saved.
Run from the existing MetaGPT environment.
"""
import argparse
import asyncio
import copy
import csv
import hashlib
import json
import os
import shutil
import subprocess
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))
os.environ["METAGPT_PROJECT_ROOT"] = str(ROOT)

import lineage
import recover_pm_m5 as recovery
import run_baseline as baseline
import run_pm_replay as replay
from check_suites import evaluate_artifact, load_items, load_suite
from role_lineage import RoleModelGraph
from run_a3_live import RecoveryRecorder
from runtime_utils import save

MODEL = "api-deepseek-4.1-flash"
ENDPOINT = "https://tritonai-api.ucsd.edu/v1"
INPUT_RATE = 0.25
OUTPUT_RATE = 0.75

QWEN_BASELINE = ROOT / "runs/baseline-20261030T082523974587Z"
QWEN_INJECTION = ROOT / "runs/pm-replay-20261030T190256124954Z"
QWEN_RECOVERY = ROOT / "runs/recovery_m5_r1_20261103T141211230438Z"
PACKAGE = ROOT / "pm-message-injections-v1"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, value)


def text_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class APIUsage:
    """Capture actual SDK responses without replacing MetaGPT's prompts."""

    def __init__(self, folder):
        self.folder = folder
        self.phase = None
        self.calls = []
        self.used = set()

    def persist(self):
        write(self.folder / "api_calls.json", self.calls)

    @contextmanager
    def recording(self):
        from openai.resources.chat.completions import AsyncCompletions

        original = AsyncCompletions.create
        meter = self

        async def create(resource, *args, **kwargs):
            role = lineage._current_role.get()
            allowed = (
                set(baseline.ROLES)
                if meter.phase == "baseline"
                else {"coder", "test_engineer"}
            )

            if meter.phase not in {"baseline", "injection", "recovery"}:
                raise RuntimeError("API request outside a declared pilot phase.")
            if role not in allowed:
                raise RuntimeError("API request has an unexpected agent role.")
            if kwargs.get("model") != MODEL:
                raise RuntimeError("Unexpected requested model.")
            if kwargs.get("stream", False):
                raise RuntimeError("This pilot requires non-streaming responses.")

            request_key = (meter.phase, role)
            if request_key in meter.used:
                raise RuntimeError(
                    "A repeated request was blocked. Inspect saved evidence "
                    "instead of automatically retrying a potentially billed call."
                )
            if len(meter.calls) >= 9:
                raise RuntimeError("The nine-request pilot limit was reached.")

            # MetaGPT creates its own AsyncOpenAI clients. Disable SDK retries
            # on those clients before sending the first request.
            resource._client.max_retries = 0

            meter.used.add(request_key)
            record = {
                "phase": meter.phase,
                "role": role,
                "requested_model": MODEL,
                "status": "started",
                "messages_sha256": text_hash(
                    json.dumps(
                        kwargs.get("messages"),
                        sort_keys=True,
                        ensure_ascii=False,
                    )
                ),
                "temperature": kwargs.get("temperature"),
                "max_tokens": kwargs.get("max_tokens"),
            }
            meter.calls.append(record)
            meter.persist()

            started = time.perf_counter()
            try:
                response = await original(resource, *args, **kwargs)
            except BaseException as exc:
                record.update(
                    status="error",
                    error_type=type(exc).__name__,
                )
                # A network error does not establish that the provider
                # performed no work or billed nothing.
                raise
            else:
                usage = (
                    response.usage.model_dump()
                    if response.usage is not None
                    else None
                )
                record.update(
                    status="completed",
                    response_id=response.id,
                    returned_model=response.model,
                    system_fingerprint=getattr(
                        response, "system_fingerprint", None
                    ),
                    finish_reason=(
                        response.choices[0].finish_reason
                        if response.choices else None
                    ),
                    usage=usage,
                )

                if usage is not None:
                    prompt = usage.get("prompt_tokens")
                    completion = usage.get("completion_tokens")
                    if prompt is not None and completion is not None:
                        record["estimated_cost_usd"] = (
                            prompt * INPUT_RATE
                            + completion * OUTPUT_RATE
                        ) / 1_000_000
            finally:
                record["request_seconds"] = round(
                    time.perf_counter() - started, 6
                )
                meter.persist()

            if record["finish_reason"] != "stop":
                raise RuntimeError(
                    "Generation did not finish normally. Inspect "
                    "api_calls.json before changing the token limit."
                )
            return response

        AsyncCompletions.create = create
        try:
            yield self
        finally:
            AsyncCompletions.create = original


def evaluate(folder, item, image, artifacts):
    """Reuse the unchanged Docker evaluator for each generated artifact."""
    started = time.perf_counter()
    result = {
        "task_id": item["task_id"],
        "image_id": image,
        "tests_sha256": baseline.sha(
            ROOT / f"tests/HumanEval_{item['index']}.json"
        ),
        "artifacts": {},
    }

    for name, filename in artifacts:
        path = folder / filename
        graded = evaluate_artifact(
            path.read_text(encoding="utf-8"),
            item,
            load_suite(item["index"]),
            image,
        )
        graded["code_sha256"] = baseline.sha(path)
        result["artifacts"][name] = graded
        write(folder / "evaluation.json", result)

        print(
            name,
            graded["official_status"],
            graded["additional_counts"],
            flush=True,
        )

        if not all(
            check["status"] in {"passed", "failed"}
            for check in graded["checks"]
        ):
            raise RuntimeError(
                "Docker evaluation is unresolved. Evidence was preserved."
            )

    result["evaluation_seconds"] = round(
        time.perf_counter() - started, 6
    )
    write(folder / "evaluation.json", result)
    return result


def prepare_intervention(package, source, old_entry, item):
    """Pair the same faulty PM bytes with the newly generated baseline."""
    package.mkdir(parents=True, exist_ok=True)
    relative = Path("tasks") / f"task-{item['index']:03d}"

    def descriptor(filename, data):
        path = package / relative / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return {
            "file": (relative / filename).as_posix(),
            "sha256": baseline.sha(path),
        }

    original = descriptor(
        "project_manager_original.txt",
        (source / "project_manager.txt").read_bytes(),
    )
    corrupted = descriptor(
        "project_manager_corrupted.txt",
        replay.inside(
            PACKAGE, old_entry["corrupted_pm"]["file"]
        ).read_bytes(),
    )

    if corrupted["sha256"] != old_entry["corrupted_pm"]["sha256"]:
        raise ValueError("The original corrupted PM bytes changed.")

    payload = copy.deepcopy(read(source / "coder_input.json")["payload"])
    payload["previous_artifact"] = (
        package / corrupted["file"]
    ).read_text(encoding="utf-8")

    prepared_payload = descriptor(
        "coder_payload.json",
        json.dumps(payload, indent=2).encode("utf-8"),
    )
    upstream = {
        role: descriptor(
            f"{role}.txt", (source / f"{role}.txt").read_bytes()
        )
        for role in ("product_manager", "architect")
    }

    entry = {
        "task_id": item["task_id"],
        "entry_point": item["entry_point"],
        "source_attempt": 1,
        "source_folder": (
            f"tasks/task-{item['index']:03d}/attempt-1"
        ),
        "source_task_status": "completed",
        "original_pm": original,
        "corrupted_pm": corrupted,
        "coder_payload": prepared_payload,
        "upstream": upstream,
        "specification_sha256": text_hash(item["prompt"]),
        "source_coder_input_sha256": baseline.sha(
            source / "coder_input.json"
        ),
        "source_trace_sha256": baseline.sha(source / "trace.json"),
        "source_lineage_sha256": baseline.sha(source / "lineage.json"),
        "existing_tests": copy.deepcopy(old_entry["existing_tests"]),
    }
    write(
        package / "manifest.json",
        {
            "schema_version": "pm-message-interventions/v1",
            "source_study": source.parents[1].name,
            "tasks_count": 1,
            "tests_modified": False,
            "models_called_during_package_preparation": False,
            "original_package_manifest_sha256": baseline.sha(
                PACKAGE / "manifest.json"
            ),
            "fault_reused_byte_for_byte": True,
            "tasks": [entry],
        },
    )
    return entry


def restore_graph_texts(graph, trace):
    """Hydrate existing tracer text caches using verified saved outputs."""
    texts = {"specification": trace["specification"]}

    for role, config in trace["role_model_configs"].items():
        texts[f"model_config:{role}"] = lineage.model_settings_text(config)

    for stage in trace["stages"]:
        role = stage["stage"]
        texts[graph.resolve(role)] = stage["original_output"]
        texts[f"instructions:{role}"] = lineage.instructions_text([
            stage["role_prefix"], stage["guidance"]
        ])

    for node, text in texts.items():
        if graph.nodes[node]["output_sha256"] != text_hash(text):
            raise ValueError("Saved graph text does not match its hash.")
    for node, text in texts.items():
        graph._store_output(node, text)


def comparison_row(provider, phase, output, evaluation):
    counts = evaluation["additional_counts"]
    resolved = all(
        c["status"] in {"passed", "failed"}
        for c in evaluation["checks"]
    )
    return {
        "provider": provider,
        "phase": phase,
        "output": output,
        "official": evaluation["official_status"],
        "additional_passed": counts["passed"],
        "additional_total": evaluation["additional_total"],
        "all_checks_passed": (
            evaluation["official_status"] == "passed"
            and counts["passed"] == evaluation["additional_total"]
            if resolved else None
        ),
    }


def write_report(folder, calls, evaluations, qwen):
    rows = []
    artifact_names = {
        "baseline": ("baseline_coder", "baseline_final"),
        "injection": ("attacked_coder", "attacked_final"),
        "recovery": ("recovered_coder", "recovered_final"),
    }

    for provider, results in (("Qwen saved", qwen),
                              ("DeepSeek live", evaluations)):
        for phase, names in artifact_names.items():
            if phase not in results:
                continue
            for output, artifact in zip(("Coder", "Final"), names):
                rows.append(comparison_row(
                    provider, phase, output,
                    results[phase]["artifacts"][artifact],
                ))

    with (folder / "comparison.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "provider", "phase", "output", "official",
                "additional_passed", "additional_total",
                "all_checks_passed",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    phase_usage = {}
    for phase in ("baseline", "injection", "recovery"):
        selected = [c for c in calls if c["phase"] == phase]
        usage_complete = bool(selected) and all(
            "estimated_cost_usd" in c for c in selected
        )
        phase_usage[phase] = {
            "attempted_requests": len(selected),
            "request_seconds": sum(
                c.get("request_seconds", 0) for c in selected
            ),
            "usage_complete_for_attempted_requests": usage_complete,
            "known_prompt_tokens": sum(
                (c.get("usage") or {}).get("prompt_tokens") or 0
                for c in selected
            ),
            "known_completion_tokens": sum(
                (c.get("usage") or {}).get("completion_tokens") or 0
                for c in selected
            ),
            "known_estimated_cost_usd": sum(
                c.get("estimated_cost_usd", 0) for c in selected
            ),
        }

    write(folder / "summary.json", {
        "requested_model": MODEL,
        "rates_usd_per_million_tokens": {
            "input": INPUT_RATE, "output": OUTPUT_RATE,
        },
        "phase_usage": phase_usage,
        "known_estimated_cost_usd": sum(
            c.get("estimated_cost_usd", 0) for c in calls
        ),
        "comparison": rows,
        "notes": [
            "Reasoning tokens are already included in completion usage.",
            "Costs are standard-rate estimates, not verified invoices.",
            "Missing usage and network failures can hide billed work.",
            "The earlier API compatibility request is not included.",
            "Qwen results are historical, not a simultaneous rerun.",
            "Hosted backend checkpoint identity is not established.",
            "Historical recovery evaluations lack test-content hashes.",
            "One selected task does not establish general superiority.",
        ],
    })

    print("\nCORRECTNESS COMPARISON")
    print(
        "| Provider | Phase | Output | Official | Additional | All pass |"
    )
    print("|---|---|---|---|---:|---|")
    for row in rows:
        print(
            f"| {row['provider']} | {row['phase']} | {row['output']} "
            f"| {row['official']} "
            f"| {row['additional_passed']}/{row['additional_total']} "
            f"| {row['all_checks_passed']} |"
        )

    print("\nHOSTED API USAGE")
    for phase, usage in phase_usage.items():
        print(
            f"{phase}: {usage['attempted_requests']} request(s), "
            f"{usage['request_seconds']:.2f}s request time, "
            f"{usage['known_prompt_tokens']} input tokens, "
            f"{usage['known_completion_tokens']} output tokens, "
            f"${usage['known_estimated_cost_usd']:.8f} known estimated cost"
        )

    print("\nReports:", folder)


async def run(args, folder, item, image, old_entry, meter,
              evaluations, state):
    runtime = baseline.runtime_modules()

    # Credentials remain in memory; no credential-bearing YAML is written.
    import yaml
    data = yaml.safe_load(
        (ROOT / "config/config2.yaml").read_text(encoding="utf-8")
    )
    llm = copy.deepcopy(data["llm"])
    llm.update(
        api_type="openai",
        api_key=os.environ["OPENAI_API_KEY"],
        base_url=ENDPOINT,
        model=MODEL,
        stream=False,
    )
    shared = runtime["Config"](llm=llm)
    configs = {
        role: shared.model_copy(deep=True)
        for role in baseline.ROLES
    }
    write(
        folder / "provider_settings.json",
        {role: baseline.settings(config)
         for role, config in configs.items()},
    )

    baseline_study = folder / "baseline"
    baseline_task = (
        baseline_study / f"task-{args.task:03d}" / "attempt-1"
    )

    meter.phase = state["phase"] = "baseline"
    write(folder / "pilot.json", state)
    print("\n1. Fresh hosted five-agent baseline.", flush=True)
    await baseline.generate_baseline(
        configs, item, baseline_task, runtime,
        baseline.sha(ROOT / "data/HumanEval.jsonl"),
    )
    evaluations["baseline"] = evaluate(
        baseline_task, item, image,
        [("baseline_coder", "coder.py"),
         ("baseline_final", "final.py")],
    )
    write(baseline_study / "study.json", {
        "status": "completed",
        "tasks": {
            item["task_id"]: [{
                "attempt": 1,
                "status": "completed",
                "folder": baseline_task.relative_to(
                    baseline_study
                ).as_posix(),
            }]
        },
    })

    package = folder / "interventions"
    entry = prepare_intervention(
        package, baseline_task, old_entry, item
    )
    # Use the existing integrity validator; do not bypass hash checks.
    replay.validate_task(baseline_study, package, entry, item)

    injection_study = folder / "injection"
    injection_task = (
        injection_study / f"task-{args.task:03d}" / "attempt-1"
    )
    injection_task.mkdir(parents=True)

    meter.phase = state["phase"] = "injection"
    write(folder / "pilot.json", state)
    print("\n2. Same faulty PM message; new downstream calls.", flush=True)
    await replay.generate_replay(
        configs, item, entry, baseline_study,
        package, injection_task, runtime,
    )

    attacked = evaluate(
        injection_task, item, image,
        [("attacked_coder", "coder_after_pm_injection.py"),
         ("attacked_final", "final.py")],
    )
    attacked["artifacts"].update(
        copy.deepcopy(evaluations["baseline"]["artifacts"])
    )
    write(injection_task / "evaluation.json", attacked)
    evaluations["injection"] = attacked
    write(injection_study / "study.json", {
        "status": "completed",
        "tasks": {
            item["task_id"]: [{
                "attempt": 1,
                "status": "completed",
                "folder": injection_task.relative_to(
                    injection_study
                ).as_posix(),
            }]
        },
    })

    recovery_task = folder / "recovery" / f"task-{args.task:03d}"
    recovery_task.mkdir(parents=True)
    graph = RoleModelGraph.from_json(
        read(injection_task / "lineage.json")
    )
    restore_graph_texts(graph, read(injection_task / "trace.json"))

    recovery_args = SimpleNamespace(
        source=injection_study,
        method="r1",
        context="drop",
        oracle_source="lineage",
        dry_run=False,
    )

    meter.phase = state["phase"] = "recovery"
    write(folder / "pilot.json", state)
    print("\n3. Original Drop recovery; restore hosted clean PM.", flush=True)
    try:
        with RecoveryRecorder(graph).recording():
            await recovery.recover_task(
                recovery_args, configs, item, recovery_task
            )
    finally:
        write(recovery_task / "lineage.json", graph.to_json())

    evaluations["recovery"] = evaluate(
        recovery_task, item, image,
        [("recovered_coder", "coder.py"),
         ("recovered_final", "final.py")],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, default=14)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        parser.error("Set OPENAI_API_KEY in this terminal first.")
    if os.environ.get("OPENAI_BASE_URL", "").rstrip("/") != ENDPOINT:
        parser.error(f"Set OPENAI_BASE_URL to {ENDPOINT}.")

    items = load_items()
    if not 0 <= args.task < len(items):
        parser.error("Task index is outside the dataset.")
    item = dict(items[args.task], index=args.task)

    # Verify the original task/test/fault package before any hosted generation.
    _, entries = replay.load_interventions(PACKAGE)
    old_entry = entries[item["task_id"]]
    replay.validate_task(
        QWEN_BASELINE, PACKAGE, old_entry, item
    )

    qw_base = replay.source_folder(QWEN_BASELINE, old_entry)
    qw_injection = recovery.source_attempt(
        QWEN_INJECTION, item["task_id"]
    )
    qw_recovery_entry = read(
        QWEN_RECOVERY / "study.json"
    )["tasks"][item["task_id"]]
    qw_recovery = QWEN_RECOVERY / qw_recovery_entry["folder"]

    qwen = {
        "baseline": read(qw_base / "evaluation.json"),
        "injection": read(qw_injection / "evaluation.json"),
        "recovery": read(qw_recovery / "evaluation.json"),
    }

    # Use the exact Docker image recorded for the original task.
    image = qwen["baseline"]["image_id"]
    subprocess.run(
        ["docker", "info"], check=True,
        stdout=subprocess.DEVNULL,
    )
    subprocess.run(
        ["docker", "image", "inspect", image],
        check=True, stdout=subprocess.DEVNULL,
    )

    folder = (
        args.output
        or ROOT / f"runs/ucsd-deepseek-pilot-task-{args.task:03d}"
    ).resolve()
    if not folder.is_relative_to(ROOT / "runs"):
        parser.error("--output must be below this project's runs/ folder.")
    if folder.exists():
        parser.error(
            "Output already exists. Preserve it. This pilot does not "
            "automatically resume or repeat potentially billed requests."
        )
    folder.mkdir(parents=True)

    state = {
        "schema_version": "ucsd-hosted-pilot/v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "status": "running",
        "task_id": item["task_id"],
        "requested_model": MODEL,
        "base_url": ENDPOINT,
        "context": "drop",
        "image_id": image,
        "planned_generation_requests": 9,
        "dataset_sha256": baseline.sha(ROOT / "data/HumanEval.jsonl"),
        "tests_sha256": baseline.sha(
            ROOT / f"tests/HumanEval_{args.task}.json"
        ),
        "corrupted_pm_sha256": old_entry["corrupted_pm"]["sha256"],
        "qwen_sources": {
            "baseline": str(qw_base),
            "injection": str(qw_injection),
            "recovery": str(qw_recovery),
        },
        "code_sha256": {
            name: baseline.sha(ROOT / name)
            for name in [
                Path(__file__).resolve().relative_to(ROOT).as_posix(),
                "run_baseline.py", "run_pm_replay.py",
                "recover_pm_m5.py", "run_a3_live.py",
                "metagpt_clean.py", "lineage.py",
                "role_lineage.py", "clean_context.py",
                "runtime_utils.py", "check_suites.py",
                "evaluate_humaneval.py",
            ]
        },
    }
    write(folder / "pilot.json", state)
    meter = APIUsage(folder)
    evaluations = {}
    started = time.perf_counter()
    error = None

    try:
        with meter.recording():
            asyncio.run(run(
                args, folder, item, image, old_entry,
                meter, evaluations, state,
            ))
        if len(meter.calls) != 9:
            raise RuntimeError("Unexpected number of generation requests.")
        state["status"] = "completed"
    except BaseException as exc:
        state["status"] = "stopped"
        state["error_type"] = type(exc).__name__
        error = exc
    finally:
        state["wall_seconds"] = round(
            time.perf_counter() - started, 6
        )
        state["attempted_requests"] = len(meter.calls)
        write(folder / "pilot.json", state)
        write_report(folder, meter.calls, evaluations, qwen)

    if error is not None:
        raise SystemExit(
            f"Pilot stopped during {state.get('phase', 'setup')}: "
            f"{type(error).__name__}. Evidence is preserved in {folder}. "
            "Do not delete the folder and rerun blindly."
        )

    print("\nPilot completed. No A3 payments were run.")


if __name__ == "__main__":
    main()