"""Evaluate saved corrected code now, using the existing Docker evaluator."""
import argparse
import json
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

from a3_check_recovery import check_recovery
from check_suites import evaluate_artifact, load_items, load_suite
from generate_final_project_report import all_pass
from run_baseline import sha
from runtime_utils import save

ROOT = Path(__file__).resolve().parent


def validate_fresh(initial_path, recovery_folder, image_tag, output_path):
    initial_path = Path(initial_path).resolve()
    recovery_folder = Path(recovery_folder).resolve()
    output_path = Path(output_path).resolve()

    if output_path.exists():
        raise ValueError("Use a new output file; preserve previous evaluations.")

    # Reuse the existing source-pairing and recovery-integrity checks.
    historical = check_recovery(
        initial_path, recovery_folder, allow_unresolved=True
    )
    task_id = historical["task_id"]
    index = int(task_id.split("/")[-1])

    study = json.loads(
        (recovery_folder / "study.json").read_text(encoding="utf-8")
    )
    task_folder = recovery_folder / study["tasks"][task_id]["folder"]
    code_path = task_folder / "final.py"

    paths = {
        "code": code_path,
        "dataset": ROOT / "data/HumanEval.jsonl",
        "additional_tests": ROOT / f"tests/HumanEval_{index}.json",
        "suite_evaluator": ROOT / "check_suites.py",
        "docker_evaluator": ROOT / "evaluate_humaneval.py",
    }
    before = {name: sha(path) for name, path in paths.items()}

    if before["code"] != historical["code_sha256"]:
        raise ValueError("Corrected code changed after integrity validation.")

    items = load_items()
    item = items[index]
    suite = load_suite(index)
    if item["task_id"] != task_id or suite["task_id"] != task_id:
        raise ValueError("Dataset or additional suite task mismatch.")

    code = code_path.read_text(encoding="utf-8")

    subprocess.run(
        ["docker", "info"],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    # Resolve the tag once and evaluate using its immutable local image ID.
    image_id = subprocess.check_output(
        ["docker", "image", "inspect", image_tag, "--format", "{{.Id}}"],
        text=True,
    ).strip()

    evaluation = evaluate_artifact(code, item, suite, image_id)
    after = {name: sha(path) for name, path in paths.items()}

    expected = {
        ("additional", case["name"]) for case in suite["cases"]
    } | {("official", "official_humaneval")}
    checks = evaluation["checks"]
    recorded = [(check["kind"], check["name"]) for check in checks]

    inputs_unchanged = before == after
    coverage_complete = (
        len(recorded) == len(expected) and set(recorded) == expected
    )
    resolved = all(
        check["status"] in ("passed", "failed") for check in checks
    )
    eligible = (
        inputs_unchanged
        and coverage_complete
        and resolved
        and all_pass(evaluation)
    )

    status = (
        "inputs_changed" if not inputs_unchanged
        else "coverage_mismatch" if not coverage_complete
        else "evaluation_unresolved" if not resolved
        else "passed" if eligible
        else "failed"
    )

    result = {
        "task_id": task_id,
        "context": historical["context"],
        "recovery_folder": str(recovery_folder),
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "validation_source": "fresh_docker_evaluation",
        "code_sha256": before["code"],
        "input_hashes_before": before,
        "input_hashes_after": after,
        "image_id": image_id,
        "status": status,
        "eligible_for_repayment": eligible,
        "evaluation": evaluation,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save(output_path, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True)
    parser.add_argument("--image", default="python:3.11-slim")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output or (
        args.initial.resolve().parent
        / "fresh-validation"
        / f"{stamp}-{uuid.uuid4().hex[:8]}.json"
    )

    result = validate_fresh(
        args.initial, args.recovery, args.image, output
    )
    evaluation = result["evaluation"]
    print("Task:", result["task_id"])
    print("Status:", result["status"])
    print("Official suite:", evaluation["official_status"])
    print("Additional checks:", evaluation["additional_counts"])
    print("Eligible for repayment:", result["eligible_for_repayment"])
    print("Saved:", output)
    print("No model calls or payments were made.")

    if result["status"] not in ("passed", "failed"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()