"""Measure post-injection recovery regressions, classified by baseline outcome."""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODES = ("drop", "stale", "retract", "both")


def outcome(artifact):
    checks = artifact.get("checks", [])
    if not checks:
        return "unresolved"
    if any(c.get("status") not in ("passed", "failed") for c in checks):
        return "unresolved"
    return (
        "passed"
        if all(c["status"] == "passed" for c in checks)
        else "failed"
    )


def failed_checks(artifact):
    return sorted(
        f"{c['kind']}:{c['name']}"
        for c in artifact.get("checks", [])
        if c.get("status") == "failed"
    )


def sorted_tasks(tasks):
    return sorted(tasks, key=lambda task: int(task.split("/")[-1]))


def analyse(data):
    rows = []
    task_ids = [task["task_id"] for task in data["rows"]]
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("Duplicate task IDs in report evidence.")

    for task in data["rows"]:
        baseline = task["conditions"]["baseline"]["tester"]
        injected = task["conditions"]["injection"]["tester"]
        baseline_status = outcome(baseline)
        injected_status = outcome(injected)

        source_pass_verified = (
            task["execution"] == "completed"
            and not injected.get("issues")
            and injected_status == "passed"
        )

        for mode in MODES:
            recovered = task["conditions"][mode]["tester"]
            recovered_status = outcome(recovered)
            recovery = task.get("recovery", {}).get(mode, {})

            # Conservatively exclude comparisons with evidence problems.
            issues = list(dict.fromkeys(
                task.get("issues", [])
                + baseline.get("issues", [])
                + injected.get("issues", [])
                + recovered.get("issues", [])
            ))
            if recovery.get("status") != "completed":
                issues.append("Recovery generation is incomplete.")
            if recovery.get("clean_pm_verified") is not True:
                issues.append("PM restoration is not verified.")

            eligible = (
                source_pass_verified
                and not issues
                and baseline_status in ("passed", "failed")
                and recovered_status in ("passed", "failed")
            )
            regression = eligible and recovered_status == "failed"

            if not source_pass_verified:
                category = "not_eligible_or_source_unverified"
            elif not eligible:
                category = "eligible_but_evidence_unverified_or_unresolved"
            elif recovered_status == "passed":
                category = "retained_post_injection_pass"
            elif baseline_status == "failed":
                category = "lost_injection_era_improvement"
            else:
                category = "regression_on_previously_stable_task"

            baseline_failures = failed_checks(baseline)
            recovered_failures = failed_checks(recovered)

            rows.append({
                "task_id": task["task_id"],
                "function": task.get("function", ""),
                "recovery_mode": mode,
                "baseline_status": baseline_status,
                "post_injection_status": injected_status,
                "recovered_status": recovered_status,
                "verified_post_injection_pass": source_pass_verified,
                "included_in_denominator": eligible,
                "post_injection_regression": regression,
                "also_failed_in_baseline": (
                    regression and baseline_status == "failed"
                ),
                "passed_in_baseline": (
                    regression and baseline_status == "passed"
                ),
                "category": category,
                "baseline_failed_checks": json.dumps(baseline_failures),
                "recovered_failed_checks": json.dumps(recovered_failures),
                "same_failed_check_set": (
                    baseline_failures == recovered_failures
                    if regression and baseline_status == "failed"
                    else None
                ),
                "baseline_code_sha256": baseline.get("code_hash", ""),
                "injected_code_sha256": injected.get("code_hash", ""),
                "recovered_code_sha256": recovered.get("code_hash", ""),
                "evidence_notes": "; ".join(dict.fromkeys(issues)),
            })

    summary = {}
    for mode in MODES:
        selected = [r for r in rows if r["recovery_mode"] == mode]
        source_passes = sum(
            r["verified_post_injection_pass"] for r in selected
        )
        denominator = sum(r["included_in_denominator"] for r in selected)
        regressions = [
            r for r in selected if r["post_injection_regression"]
        ]

        baseline_failed = sorted_tasks(
            r["task_id"] for r in regressions if r["also_failed_in_baseline"]
        )
        baseline_passed = sorted_tasks(
            r["task_id"] for r in regressions if r["passed_in_baseline"]
        )

        if len(baseline_failed) + len(baseline_passed) != len(regressions):
            raise ValueError("Baseline classification is inconsistent.")

        summary[mode] = {
            "tasks_selected": len(selected),
            "verified_post_injection_passing_tasks": source_passes,
            "evaluated_eligible_tasks": denominator,
            "excluded_eligible_tasks": source_passes - denominator,
            "regressions": len(regressions),
            "regression_rate_percent": (
                round(100 * len(regressions) / denominator, 4)
                if denominator else None
            ),
            "also_failed_in_baseline": len(baseline_failed),
            "passed_in_baseline": len(baseline_passed),
            "also_failed_in_baseline_task_ids": baseline_failed,
            "passed_in_baseline_task_ids": baseline_passed,
        }

    return rows, summary


def make_report(summary):
    lines = [
        "# Recovery regressions classified by baseline outcome",
        "",
        "Cohort: reviewed final solutions that passed after PM injection.",
        "Passing requires the official suite and every additional check.",
        "",
        "| Mode | Evaluated eligible | Passing → failing after recovery | Regression rate | Also failed in baseline | Passed in baseline | Excluded eligible |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for mode, s in summary.items():
        rate = s["regression_rate_percent"]
        label = "N/A" if rate is None else f"{rate:.2f}%"
        lines.append(
            f"| {mode.capitalize()} | {s['evaluated_eligible_tasks']} | "
            f"{s['regressions']} | {label} | "
            f"{s['also_failed_in_baseline']} | "
            f"{s['passed_in_baseline']} | "
            f"{s['excluded_eligible_tasks']} |"
        )

    lines.extend(["", "## Task-level comparison", ""])
    for mode, s in summary.items():
        lines.extend([
            f"### {mode.capitalize()}",
            "",
            "**Baseline failed → injection passed → recovery failed:**",
            "",
            ", ".join(s["also_failed_in_baseline_task_ids"]) or "None",
            "",
            "**Baseline passed → injection passed → recovery failed:**",
            "",
            ", ".join(s["passed_in_baseline_task_ids"]) or "None",
            "",
        ])

    lines.extend([
        "## Interpretation",
        "",
        "- Regression rate = post-injection passing → recovery failing tasks / evaluated eligible tasks.",
        "- Also failed in baseline identifies losses of injection-era improvements.",
        "- Passed in baseline identifies regressions on previously stable tasks.",
        "- The two baseline categories sum to the regression count.",
        "- A task failing twice does not establish that the same underlying bug returned.",
        "- per_task.csv includes failed-check sets for closer inspection.",
        "- Missing or unresolved evidence is excluded, not counted as program failure.",
        "- N/A means no eligible evaluated tasks, not zero regressions.",
        "- These are historical-evaluation results, not fresh live measurements.",
        "- Historical recovery evaluations lack test-content hashes.",
        "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--injection",
        type=Path,
        default=ROOT / "runs/pm-replay-20261030T190256124954Z",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = (
        args.output.resolve()
        if args.output
        else ROOT / "runs/benchmarks" / f"regression-baseline-context-{stamp}"
    )
    if output.exists():
        raise ValueError("Output exists. Choose a new directory.")

    generator = ROOT / "generate_final_project_report.py"
    with tempfile.TemporaryDirectory() as temporary:
        report_path = Path(temporary) / "comparison.html"
        completed = subprocess.run(
            [
                sys.executable,
                str(generator),
                "--root", str(ROOT),
                "--injection", str(args.injection.resolve()),
                "--output", str(report_path),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if completed.returncode:
            raise RuntimeError(
                "Report generation failed:\n"
                + completed.stdout
                + completed.stderr
            )
        data = json.loads(
            report_path.with_suffix(".json").read_text(encoding="utf-8")
        )

    rows, summary = analyse(data)
    if not rows:
        raise ValueError("No task evidence available.")

    output.mkdir(parents=True, exist_ok=False)
    with (output / "per_task.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    result = {
        "metric": "recovery_regression_with_baseline_context",
        "reference": "Post-injection reviewed final code",
        "baseline_context": "Original clean baseline reviewed final code",
        "comparison": "Recovered reviewed final code",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "injection_study": data["injection"],
        "recovery_sources": data["sources"],
        "report_generator_sha256": hashlib.sha256(
            generator.read_bytes()
        ).hexdigest(),
        "report_warnings": data.get("warnings", []),
        "summary": summary,
    }
    (output / "summary.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    report = make_report(summary)
    (output / "README.md").write_text(report, encoding="utf-8")
    print(report)
    print("Saved:", output)
    print("No model calls, Docker executions, or historical changes.")


if __name__ == "__main__":
    main()