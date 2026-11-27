"""Validate fresh Docker evidence before using it for payment approval."""
import json
from pathlib import Path

from a3_check_recovery import check_recovery
from check_suites import load_suite
from generate_final_project_report import all_pass
from run_baseline import sha

ROOT = Path(__file__).resolve().parent


def load_fresh_validation(initial_path, recovery_folder, evidence_path):
    historical = check_recovery(
        initial_path, recovery_folder, allow_unresolved=True
    )
    evidence_path = Path(evidence_path).resolve()
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))

    if evidence["validation_source"] != "fresh_docker_evaluation":
        raise ValueError("Expected fresh Docker evaluation evidence.")
    if evidence["task_id"] != historical["task_id"]:
        raise ValueError("Fresh evaluation belongs to a different task.")
    if Path(evidence["recovery_folder"]).resolve() != Path(
        recovery_folder
    ).resolve():
        raise ValueError("Fresh evaluation belongs to another recovery.")
    if evidence["context"] != historical["context"]:
        raise ValueError("Recovery context differs.")
    if evidence["code_sha256"] != historical["code_sha256"]:
        raise ValueError("Fresh evaluation belongs to different code.")
    if not evidence["image_id"]:
        raise ValueError("Fresh evaluation has no Docker image identity.")

    recovery_folder = Path(recovery_folder).resolve()
    study = json.loads(
        (recovery_folder / "study.json").read_text(encoding="utf-8")
    )
    task_id = historical["task_id"]
    index = int(task_id.split("/")[-1])
    task_folder = recovery_folder / study["tasks"][task_id]["folder"]

    paths = {
        "code": task_folder / "final.py",
        "dataset": ROOT / "data/HumanEval.jsonl",
        "additional_tests": ROOT / f"tests/HumanEval_{index}.json",
        "suite_evaluator": ROOT / "check_suites.py",
        "docker_evaluator": ROOT / "evaluate_humaneval.py",
    }
    current = {name: sha(path) for name, path in paths.items()}
    if (
        evidence["input_hashes_before"] != current
        or evidence["input_hashes_after"] != current
    ):
        raise ValueError("Code, tests or evaluator changed since Docker ran.")

    suite = load_suite(index)
    expected = {
        ("additional", case["name"]) for case in suite["cases"]
    } | {("official", "official_humaneval")}

    evaluation = evidence["evaluation"]
    checks = evaluation["checks"]
    recorded = [(c["kind"], c["name"]) for c in checks]
    if len(recorded) != len(expected) or set(recorded) != expected:
        raise ValueError("Fresh evaluation has incomplete check coverage.")

    additional = [c for c in checks if c["kind"] == "additional"]
    counts = {
        status: sum(c["status"] == status for c in additional)
        for status in ("passed", "failed", "timeout", "unresolved")
    }
    official = next(
        c["status"] for c in checks if c["kind"] == "official"
    )
    if (
        evaluation["additional_counts"] != counts
        or evaluation["additional_total"] != len(additional)
        or evaluation["official_status"] != official
    ):
        raise ValueError("Fresh evaluation summaries disagree with checks.")

    resolved = all(c["status"] in ("passed", "failed") for c in checks)
    eligible = resolved and all_pass(evaluation)
    expected_status = (
        "evaluation_unresolved" if not resolved
        else "passed" if eligible
        else "failed"
    )
    if (
        evidence["status"] != expected_status
        or evidence["eligible_for_repayment"] != eligible
    ):
        raise ValueError("Fresh evaluation eligibility is inconsistent.")

    return {
        **historical,
        "official_status": official,
        "additional_passed": counts["passed"],
        "additional_total": len(additional),
        "eligible_for_repayment": eligible,
        "validation_source": "fresh_docker_evaluation",
        "fresh_evaluation_file": str(evidence_path),
        "fresh_evaluation_sha256": sha(evidence_path),
        "input_hashes": current,
        "image_id": evidence["image_id"],
    }