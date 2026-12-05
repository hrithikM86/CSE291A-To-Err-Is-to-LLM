"""One live recovery attempt followed by fresh validation and payment approval."""
import argparse
import asyncio
import fcntl
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import recover_pm_m5 as recovery
from lineage import (
    CallRecorder, instructions_text, model_settings_text, payload_routes,
    sha256_text,
)
from role_lineage import RoleModelGraph
from run_baseline import sha
from runtime_utils import model_identity, save

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def restore_saved_texts(graph, source_trace, payment):
    """Restore hash-verified text for the original undeclared-input scanner."""
    texts = {"specification": source_trace["specification"]}
    for stage in source_trace["stages"]:
        role = stage["stage"]
        texts[graph.resolve(role)] = stage["original_output"]
        texts[f"instructions:{role}"] = instructions_text([
            stage["role_prefix"], stage["guidance"]
        ])
        texts[f"model_config:{role}"] = model_settings_text(
            source_trace["role_model_configs"][role]
        )
    texts[graph.resolve("competition_payment")] = json.dumps(
        payment, sort_keys=True
    )

    # Validate everything before hydrating the existing tracer's text cache.
    for node_id, text in texts.items():
        if graph.nodes[node_id].get("output_sha256") != sha256_text(text):
            raise ValueError(f"Saved source text differs from graph: {node_id}")
    for node_id, text in texts.items():
        graph._store_output(node_id, text)


class RecoveryRecorder(CallRecorder):
    """Apply existing routing/model scopes around existing recovery role calls."""

    def _wrap_role_run(self, original, method):
        recorded_run = super()._wrap_role_run(original, method)

        async def run(role, *args, **kwargs):
            payload = json.loads(args[0])
            dependencies = ["specification"]
            if payload.get("previous_stage"):
                dependencies.append(payload["previous_stage"])

            with self.graph.model_scope(role.name):
                with self.routing(payload_routes(dependencies, payload)):
                    return await recorded_run(role, *args, **kwargs)

        run.__lineage_wrapped__ = True
        return run


def run_command(script, *arguments):
    subprocess.run(
        [sys.executable, str(ROOT / script), *map(str, arguments)],
        cwd=ROOT,
        check=True,
    )


def workflow(args):
    source = args.source.resolve()
    config = args.config.resolve()
    output = args.output.resolve()

    if not output.is_relative_to(ROOT / "runs"):
        raise ValueError("Keep new prototype outputs beneath this project's runs/.")

    task_id = f"HumanEval/{args.task}"
    source_folder = recovery.source_attempt(source, task_id)
    source_trace = read(source_folder / "trace.json")
    source_evaluation = read(source_folder / "evaluation.json")

    if source_trace["status"] != "completed":
        raise ValueError("Select a completed injected source task.")
    if source_trace["task_id"] != task_id:
        raise ValueError("Source task mismatch.")

    # Use the original evaluation image so existing integrity checks remain valid.
    image_id = source_evaluation["image_id"]
    subprocess.run(
        ["docker", "info"],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    subprocess.run(
        ["docker", "image", "inspect", image_id],
        check=True,
        stdout=subprocess.DEVNULL,
    )

    task_folder = output / f"task-{args.task:03d}"
    task_folder.mkdir(parents=True, exist_ok=True)
    initial_path = task_folder / "payment_state.json"
    linked_path = task_folder / "recovery_payment_state.json"
    study_path = output / "study.json"

    # Freeze the inputs that would affect resuming this prototype.
    inputs = [
        source_folder / "trace.json",
        source_folder / "lineage.json",
        source_folder / "evaluation.json",
        source_folder / "baseline_trace.json",
        source_folder / "final.py",
        ROOT / "data/HumanEval.jsonl",
        ROOT / f"tests/HumanEval_{args.task}.json",
        ROOT / "recover_pm_m5.py",
        ROOT / "metagpt_clean.py",
        ROOT / "clean_context.py",
        ROOT / "lineage.py",
        ROOT / "role_lineage.py",
        ROOT / "runtime_utils.py",
        config,
    ]
    identity = {
        "source": str(source),
        "task_id": task_id,
        "context": args.context,
        "config": str(config),
        "image_id": image_id,
        "files": {str(path): sha(path) for path in inputs},
    }

    if study_path.exists():
        study = read(study_path)
        if study["a3_identity"] != identity:
            raise ValueError("Inputs changed. Preserve this run and use a new output.")
    else:
        study = {
            "schema_version": "a3-live-prototype/v1",
            "status": "running",
            "method": "r1",
            "context": args.context,
            "oracle_source": "lineage",
            "dry_run": False,
            "source": source.relative_to(ROOT).as_posix(),
            "indices": [args.task],
            "tasks": {
                task_id: {
                    "index": args.task,
                    "folder": task_folder.name,
                    "status": "not_started",
                }
            },
            "a3_identity": identity,
        }
        save(study_path, study)

    print("\n1. Record or reuse the initial simulated payment.", flush=True)
    run_command(
        "a3_payment.py",
        "--task", args.task,
        "--source", source,
        "--state", initial_path,
    )

    entry = study["tasks"][task_id]

    if entry["status"] == "not_started":
        print("\n2. Identify the PM fault and recover once.", flush=True)

        # Import before recording so the existing provider subclasses are loaded.
        import metagpt_clean  # noqa: F401

        configs = recovery.load_configs(config)
        study["models"] = {
            model: model_identity({
                "model": model,
                "base_url": configs["coder"].llm.base_url,
            })
            for model in sorted({c.llm.model for c in configs.values()})
        }

        items = recovery.load_items()
        item = items[args.task]
        if item["task_id"] != task_id:
            raise ValueError("Dataset task mismatch.")

        initial = read(initial_path)
        graph = RoleModelGraph.from_json(initial["lineage"])
        restore_saved_texts(graph, source_trace, initial["payment"])
        recorder = RecoveryRecorder(graph)

        recovery_args = SimpleNamespace(
            source=source,
            method="r1",
            context=args.context,
            oracle_source="lineage",
            dry_run=False,
        )

        entry["status"] = "running"
        save(study_path, study)

        try:
            with recorder.recording():
                trace = asyncio.run(
                    recovery.recover_task(
                        recovery_args, configs, item, task_folder
                    )
                )
            entry["status"] = trace["status"]
            entry["metrics"] = trace["metrics"]
        except BaseException as exc:
            entry["status"] = "interrupted_or_failed"
            entry["error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            save(task_folder / "lineage.json", graph.to_json())
            save(study_path, study)

    elif entry["status"] != "completed":
        raise RuntimeError(
            "The single recovery attempt was interrupted or failed. "
            "Partial evidence is preserved; this command will not silently "
            "make more model calls. Inspect the error before starting a "
            "separate experiment."
        )
    else:
        print("\n2. Reuse the completed live recovery; no new model calls.")

    if entry["status"] != "completed":
        raise RuntimeError("Recovery did not complete. No repayment.")

    # Preserve the original payment record and write an extended graph separately.
    initial = read(initial_path)
    linked = {
        **initial,
        "lineage": read(task_folder / "lineage.json"),
        "live_recovery_trace": str(task_folder / "trace.json"),
    }
    if linked_path.exists():
        if read(linked_path) != linked:
            raise ValueError("Recorded live graph changed. No repayment.")
    else:
        save(linked_path, linked)

    # Reuse the original recovery evaluator to produce its expected evidence
    # format. The fresh approval step below independently validates final.py.
    if not entry.get("evaluated"):
        print("\n3. Evaluate using the existing recovery evaluator.", flush=True)
        recovery.evaluate_study(output, image_id)
        study = read(study_path)
        entry = study["tasks"][task_id]

    print("\n4. Fresh validation and payment guard.", flush=True)
    approval_arguments = [
        "--initial", linked_path,
        "--recovery", output,
        "--image", image_id,
    ]
    if args.decision is not None:
        approval_arguments.extend(["--decision", args.decision])

    run_command("a3_interactive_fresh.py", *approval_arguments)

    result_path = task_folder / "fresh-interactive/result.json"
    study = read(study_path)
    if result_path.exists():
        result = read(result_path)
        study["status"] = result["status"]
        print("\nPrototype outcome:", result["status"])
    else:
        study["status"] = "awaiting_decision_or_validation"
        print("\nNo final decision/payment outcome. Evidence is preserved.")

    save(study_path, study)
    print("Run folder:", output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, default=14)
    parser.add_argument(
        "--context",
        choices=["drop", "stale", "retract", "both"],
        default="drop",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=ROOT / "runs/pm-replay-20261030T190256124954Z",
    )
    parser.add_argument(
        "--config", type=Path, default=ROOT / "config/config2.yaml"
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--decision",
        choices=["approve", "deny"],
        help=(
            "Simulate experiment authorization after validation. "
            "Omit this option for interactive approval."
        ),
    )
    args = parser.parse_args()

    if not 0 <= args.task < 164:
        parser.error("--task must be between 0 and 163.")
    if args.output is None:
        args.output = ROOT / f"runs/a3-live-task-{args.task:03d}-{args.context}"

    output = args.output.resolve()
    if not output.is_relative_to(ROOT / "runs"):
        parser.error("--output must be beneath this project's runs/ directory.")

    output.mkdir(parents=True, exist_ok=True)
    with (output / ".run.lock").open("a") as lock:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("This prototype run is already active.")
        workflow(args)


if __name__ == "__main__":
    main()