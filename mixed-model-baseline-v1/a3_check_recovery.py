"""Validate saved recovery evidence before proposing repayment."""
import argparse
import json
from pathlib import Path

from check_suites import load_suite
from generate_final_project_report import artifact_info, all_pass
from recover_pm import unwrap_code

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_recovery(
    payment_state_path, recovery_folder, *, allow_unresolved=False
):
    """Return checked recovery evidence without executing code or payments.

    allow_unresolved permits fresh evaluation after transient grading failures;
    it never makes unresolved historical results eligible for repayment.
    """
    payment_state = read(Path(payment_state_path))
    recovery_folder = Path(recovery_folder).resolve()

    task_id = payment_state["task_id"]
    index = int(task_id.split("/")[-1])
    source_folder = ROOT / payment_state["source_folder"]

    study = read(recovery_folder / "study.json")
    if study.get("method") != "r1" or study.get("dry_run"):
        raise ValueError("Select a real R1 recovery study.")

    entry = study["tasks"][task_id]
    folder = recovery_folder / entry["folder"]
    trace = read(folder / "trace.json")
    evaluation = read(folder / "evaluation.json")

    if entry["status"] != "completed" or trace["status"] != "completed":
        raise ValueError("Recovery generation is incomplete.")
    if trace["task_id"] != task_id or evaluation["task_id"] != task_id:
        raise ValueError("Recovery evidence belongs to a different task.")
    if (ROOT / trace["source_trace"]).resolve() != (
        source_folder / "trace.json"
    ).resolve():
        raise ValueError("Recovery does not match the original paid task.")

    source_evaluation = read(source_folder / "evaluation.json")
    baseline_trace = read(source_folder / "baseline_trace.json")
    stages = {s["stage"]: s for s in trace["stages"]}
    baseline_stages = {
        s["stage"]: s for s in baseline_trace["stages"]
    }

    if trace.get("clean_copy_verified") is not True:
        raise ValueError("Recovery did not verify the restored PM message.")
    if stages["project_manager"]["delivered_output"] != (
        baseline_stages["project_manager"]["delivered_output"]
    ):
        raise ValueError("Restored PM message differs from the baseline.")

    suite = load_suite(index)
    expected = {
        ("additional", case["name"]) for case in suite["cases"]
    } | {("official", "official_humaneval")}

    artifact = artifact_info(
        evaluation["artifacts"]["recovered_final"],
        folder / "final.py",
        expected,
        evaluation["image_id"],
        source_evaluation["image_id"],
    )
    issues = artifact["issues"]
    if allow_unresolved:
        # Fresh Docker validation needs code integrity, not a successful prior
        # evaluation. Preserve every other artifact/provenance check.
        issues = [
            issue for issue in issues
            if issue != "Missing, timeout or unresolved checks"
        ]
    if issues:
        raise ValueError("; ".join(issues))
    if artifact["code"] != unwrap_code(
        stages["test_engineer"]["delivered_output"]
    ):
        raise ValueError("Saved code differs from recorded recovery output.")

    return {
        "task_id": task_id,
        "context": study["context"],
        "recovery_folder": str(recovery_folder),
        "code_sha256": artifact["code_hash"],
        "official_status": artifact["official"],
        "additional_passed": artifact["passed"],
        "additional_total": artifact["total"],
        "eligible_for_repayment": all_pass(artifact),
        "validation_source": "saved_evaluation",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, default=14)
    parser.add_argument("--state", type=Path)
    parser.add_argument(
        "--recovery", type=Path,
        default=ROOT / "runs/recovery_m5_r1_20261103T141211230438Z",
    )
    args = parser.parse_args()

    state_path = args.state or (
        ROOT / f"runs/a3-payment-demo/task-{args.task:03d}/payment_state.json"
    )
    result = check_recovery(state_path, args.recovery)
    print(json.dumps(result, indent=2))
    print(
        "PASS: eligible for repayment approval."
        if result["eligible_for_repayment"]
        else "STOP: checks failed; no repayment proposed."
    )


if __name__ == "__main__":
    main()