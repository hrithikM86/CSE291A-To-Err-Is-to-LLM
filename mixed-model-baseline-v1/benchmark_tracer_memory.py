"""Saved-artifact memory comparison: no tracer, tracer, tracer plus A.3."""
import argparse
import contextlib
import gc
import io
import json
import statistics
import subprocess
import sys
import tempfile
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODES = ("without_tracking", "tracer", "tracer_with_a3")


def worker(args):
    # Import the same components before measuring every configuration.
    from a3_guarded_repayment import guarded_repayment
    from a3_payment import record_initial_payment
    from lineage import instructions_text, model_settings_text, payload_routes
    from recover_pm import source_attempt
    from role_lineage import RoleModelGraph
    from run_baseline import sha

    task_id = f"HumanEval/{args.task}"
    source_folder = source_attempt(args.source.resolve(), task_id)
    encoded_trace = (source_folder / "trace.json").read_text(encoding="utf-8")

    graph = None
    initial_state = None
    repayment_state = None
    samples = []

    # Temporary files contain simulated actions only.
    with tempfile.TemporaryDirectory() as temporary:
        temporary = Path(temporary)
        initial_path = temporary / "initial.json"
        output_path = temporary / "result.json"
        ledger_path = temporary / "actions.sqlite3"

        gc.collect()
        tracemalloc.start()
        trace = json.loads(encoded_trace)

        if trace["task_id"] != task_id or trace["status"] != "completed":
            raise ValueError("Select a completed saved source task.")

        def mark(stage):
            current, peak = tracemalloc.get_traced_memory()
            samples.append({
                "stage": stage,
                "current_bytes": current,
                "peak_bytes": peak,
            })

        mark("workflow_data")

        if args.worker != "without_tracking":
            graph = RoleModelGraph()
            graph.add_source("specification", trace["specification"])
            for role, config in trace["role_model_configs"].items():
                graph.add_source(
                    f"model_config:{role}",
                    model_settings_text(config),
                    kind="configuration",
                )
        mark("shared_graph_setup")

        for stage in trace["stages"]:
            role = stage["stage"]
            if stage["status"] != "completed":
                raise ValueError("Source contains an incomplete stage.")

            if graph is not None:
                instruction = instructions_text([
                    stage["role_prefix"], stage["guidance"]
                ])
                graph.add_source(
                    f"instructions:{role}",
                    instruction,
                    kind="configuration",
                )
                inputs = graph.check_inputs(
                    payload_routes(stage["depends_on"], stage["input"]),
                    json.dumps(stage["input"]),
                )
                with graph.model_scope(role):
                    inputs.append(graph.check_configuration(
                        "model_config",
                        model_settings_text(stage["model_config"]),
                        "saved_model_config",
                    ))
                inputs.append(graph.check_configuration(
                    f"instructions:{role}",
                    instruction,
                    "saved_instructions",
                ))

                node = graph.start_call(
                    role,
                    inputs,
                    kind="model_call",
                    execution="saved_artifact_replay",
                )
                graph.finish_call(node, output=stage["original_output"])

            mark(role)

        if args.worker == "tracer_with_a3":
            final_stage = next(
                s for s in trace["stages"] if s["stage"] == "test_engineer"
            )
            with contextlib.redirect_stdout(io.StringIO()):
                initial_state = record_initial_payment(
                    state_path=initial_path,
                    graph=graph,
                    producer="test_engineer",
                    artifact_text=final_stage["original_output"],
                    task_id=task_id,
                    code_hash=sha(source_folder / "final.py"),
                    source_folder=str(source_folder.relative_to(ROOT)),
                )
        mark("a3_initial_payment")

        if args.worker == "tracer_with_a3":
            with contextlib.redirect_stdout(io.StringIO()):
                repayment_state = guarded_repayment(
                    initial_path,
                    args.recovery.resolve(),
                    output_path,
                    args.decision,
                    ledger_path,
                    authorization_source="memory_benchmark_scenario",
                )
        mark("a3_validation_decision_and_ledger")

        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        active_graph = (
            repayment_state["lineage"]
            if repayment_state is not None
            else graph.to_json() if graph is not None
            else {"nodes": []}
        )
        nodes = active_graph["nodes"]

        return {
            "mode": args.worker,
            "task_id": task_id,
            "current_bytes": current,
            "peak_bytes": peak,
            "nodes": len(nodes),
            "edges": sum(len(n["inputs"]) for n in nodes),
            "a3_status": (
                repayment_state["status"] if repayment_state else None
            ),
            "samples": samples,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, default=14)
    parser.add_argument(
        "--source", type=Path,
        default=ROOT / "runs/pm-replay-20261030T190256124954Z",
    )
    parser.add_argument(
        "--recovery", type=Path,
        default=ROOT / "runs/recovery_m5_r1_20261103T141211230438Z",
    )
    parser.add_argument("--decision", choices=["approve", "deny"], default="approve")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker", choices=MODES, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.worker:
        print(json.dumps(worker(args)))
        return

    if args.trials < 1:
        parser.error("--trials must be positive.")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output or ROOT / "runs/benchmarks" / f"tracer-memory-{stamp}"
    if output.exists():
        raise ValueError("Choose a new output directory.")

    results = {mode: [] for mode in MODES}
    for trial in range(args.trials):
        for mode in MODES:
            completed = subprocess.run(
                [
                    sys.executable, str(Path(__file__).resolve()),
                    "--worker", mode,
                    "--task", str(args.task),
                    "--source", str(args.source.resolve()),
                    "--recovery", str(args.recovery.resolve()),
                    "--decision", args.decision,
                ],
                capture_output=True,
                text=True,
            )
            if completed.returncode:
                raise RuntimeError(completed.stdout + completed.stderr)
            results[mode].append(json.loads(completed.stdout))
        print(f"Completed trial {trial + 1}/{args.trials}")

    summary = {}
    for mode, runs in results.items():
        summary[mode] = {
            "median_current_bytes": statistics.median(
                r["current_bytes"] for r in runs
            ),
            "median_peak_bytes": statistics.median(
                r["peak_bytes"] for r in runs
            ),
            "nodes": runs[0]["nodes"],
            "edges": runs[0]["edges"],
            "a3_status": runs[0]["a3_status"],
        }

    baseline = summary["without_tracking"]
    for mode, values in summary.items():
        values["extra_current_bytes_vs_untracked"] = (
            values["median_current_bytes"] - baseline["median_current_bytes"]
        )
        values["difference_in_peak_bytes_vs_untracked"] = (
            values["median_peak_bytes"] - baseline["median_peak_bytes"]
        )

    stage_rows = []
    stages = [s["stage"] for s in results["without_tracking"][0]["samples"]]
    previous = {"tracer": 0, "tracer_with_a3": 0}

    for index, stage in enumerate(stages):
        untracked = statistics.median(
            run["samples"][index]["current_bytes"]
            for run in results["without_tracking"]
        )
        row = {"stage": stage}
        for mode in ("tracer", "tracer_with_a3"):
            retained = statistics.median(
                run["samples"][index]["current_bytes"]
                for run in results[mode]
            )
            overhead = retained - untracked
            row[f"{mode}_cumulative_extra_bytes"] = overhead
            row[f"{mode}_stage_change_bytes"] = overhead - previous[mode]
            previous[mode] = overhead
        stage_rows.append(row)

    output.mkdir(parents=True, exist_ok=False)
    payload = {
        "metric": "saved_artifact_python_memory",
        "task": args.task,
        "trials": args.trials,
        "summary": summary,
        "stage_breakdown": stage_rows,
        "raw_trials": results,
        "notes": [
            "Measures traced Python allocations, not total process RAM or model memory.",
            "Same saved workflow data is retained in every configuration.",
            "Shared message strings are not charged separately to every agent.",
            "A.3 includes saved validation, receipts, graph serialization and ledger handling.",
            "SQLite native allocations and database disk size are not fully captured.",
            "Stage changes can be negative when temporary allocations are released.",
            "Differences of configuration peaks are not simultaneous incremental peaks.",
            "These are replay measurements, not live agent execution measurements.",
        ],
    }
    (output / "results.json").write_text(json.dumps(payload, indent=2))

    print("\n| Configuration | Retained Python KiB | Peak Python KiB | Nodes | Edges |")
    print("|---|---:|---:|---:|---:|")
    for mode, values in summary.items():
        print(
            f"| {mode} | {values['median_current_bytes'] / 1024:.2f} | "
            f"{values['median_peak_bytes'] / 1024:.2f} | "
            f"{values['nodes']} | {values['edges']} |"
        )

    print("\n| Stage | Tracer memory change KiB | Tracer + A.3 change KiB |")
    print("|---|---:|---:|")
    for row in stage_rows:
        print(
            f"| {row['stage']} | "
            f"{row['tracer_stage_change_bytes'] / 1024:.2f} | "
            f"{row['tracer_with_a3_stage_change_bytes'] / 1024:.2f} |"
        )

    print("\nSaved:", output)
    print("No model calls or Docker executions. Payments were temporary simulations.")


if __name__ == "__main__":
    main()