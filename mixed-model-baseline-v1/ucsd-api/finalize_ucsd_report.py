"""Build the final matched-cohort report without API calls or Docker execution."""
import copy
import html
import json
from pathlib import Path
from types import SimpleNamespace

import continue_ucsd_midterm as continuation

runner = continuation.runner
ROOT = runner.ROOT

ORIGINAL = ROOT / "runs/ucsd-deepseek-midterm"
RETRIES = ROOT / "runs/ucsd-deepseek-midterm-8192"
PROBE = (
    ROOT / "runs/ucsd-deepseek-16384-once"
    / "task-032-baseline-test_engineer.json"
)
OUTPUT = ROOT / "runs/ucsd-deepseek-final-report"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def all_tasks(state):
    active = state.get("tasks", {})
    failed = state.get("generation_failures", {})
    if set(active) & set(failed):
        raise RuntimeError("Duplicate task records.")
    return {**active, **failed}


def estimated_usage(attempts):
    summary = {
        "attempted_requests": len(attempts),
        "requests_with_usage": 0,
        "known_input_tokens": 0,
        "known_output_tokens": 0,
        "known_estimated_usd": 0.0,
    }
    for attempt in attempts:
        usage = (
            (attempt.get("response") or {}).get("usage") or {}
        )
        prompt = usage.get("prompt_tokens")
        completion = usage.get("completion_tokens")
        if prompt is None or completion is None:
            continue

        summary["requests_with_usage"] += 1
        summary["known_input_tokens"] += prompt
        summary["known_output_tokens"] += completion
        summary["known_estimated_usd"] += (
            prompt * runner.INPUT_RATE
            + completion * runner.OUTPUT_RATE
        ) / 1_000_000
    return summary


def flatten(journal):
    return [
        attempt
        for attempts in journal.values()
        for attempt in attempts
    ]


def main():
    original_state = read(ORIGINAL / "study.json")
    retry_state = read(RETRIES / "study.json")
    original_tasks = all_tasks(original_state)
    retry_tasks = all_tasks(retry_state)
    original_journal = read(ORIGINAL / "api_journal.json")
    retry_journal = read(RETRIES / "api_journal.json")

    if len(original_tasks) != 164:
        raise RuntimeError("Expected 164 original task records.")

    selected = {}
    selected_requests = {}
    provenance = {}
    excluded = []

    for task_id, original_task in sorted(
        original_tasks.items(),
        key=lambda pair: pair[1]["index"],
    ):
        retry_task = retry_tasks.get(task_id)

        if retry_task and retry_task["status"] == "completed":
            task = retry_task
            source = RETRIES
            state = retry_state
            journal = retry_journal
        elif original_task["status"] == "completed":
            task = original_task
            source = ORIGINAL
            state = original_state
            journal = original_journal
        else:
            failure_task = retry_task or original_task
            excluded.append({
                "task_id": task_id,
                "status": failure_task["status"],
                "generation_failure": failure_task.get(
                    "generation_failure"
                ),
            })
            continue

        report_task = copy.deepcopy(task)

        for phase in runner.PHASES:
            entry = report_task["phases"].get(phase)
            if not entry or not (
                entry.get("generated") and entry.get("evaluated")
            ):
                raise RuntimeError(
                    f"{task_id}/{phase} is marked complete "
                    "but lacks a completed phase."
                )

            folder = (source / entry["folder"]).resolve()
            if not folder.is_relative_to(source.resolve()):
                raise RuntimeError("Unexpected task folder.")

            runner.verify_generation(
                folder, entry["generation_hashes"]
            )
            runner.evaluation_for(source, task, phase)
            entry["folder"] = str(folder)

            roles = (
                runner.ROLES
                if phase == "baseline"
                else runner.ROLES[3:]
            )
            for role in roles:
                key = f"{task['index']}:{phase}:{role}"
                attempt = journal[key][-1]
                if attempt.get("status") != "returned":
                    raise RuntimeError(
                        f"Missing returned API response: {key}"
                    )
                # These usage/timing tables represent only the selected
                # complete attempts, not discarded attempts or probes.
                selected_requests[key] = [attempt]

        selected[task_id] = report_task
        provenance[task_id] = {
            "study": str(source),
            "max_token": state["identity"]["settings"]["max_token"],
        }

    if not selected:
        raise RuntimeError("No fully evaluated tasks were found.")

    # Verify the authoritative dataset/tests used for these denominators.
    for state in (original_state, retry_state):
        files = state["identity"]["files"]
        dataset = "data/HumanEval.jsonl"
        if runner.p.baseline.sha(ROOT / dataset) != files[dataset]:
            raise RuntimeError("The dataset changed.")

        for task in selected.values():
            relative = f"tests/HumanEval_{task['index']}.json"
            if runner.p.baseline.sha(ROOT / relative) != files[relative]:
                raise RuntimeError(f"Additional tests changed: {relative}")

    additional_total = sum(
        len(runner.p.load_suite(task["index"])["cases"])
        for task in selected.values()
    )

    OUTPUT.mkdir(parents=True, exist_ok=True)
    report_state = {
        "status": "completed_matched_adaptive_budget_cohort",
        "tasks": selected,
        "additional_cases": additional_total,
    }

    # Reuse the existing report implementation with a matched cohort.
    continuation.ORIGINAL_REPORT(
        OUTPUT,
        report_state,
        SimpleNamespace(records=selected_requests),
    )

    costs = {
        "Original 2048-token study": estimated_usage(
            flatten(original_journal)
        ),
        "8192-token retry study": estimated_usage(
            flatten(retry_journal)
        ),
    }

    probe_summary = None
    if PROBE.exists():
        probe = read(PROBE)
        costs["Single 16384-token probe"] = estimated_usage([probe])
        response = probe.get("response") or {}
        choices = response.get("choices") or []
        content = (
            choices[0]["message"].get("content")
            if choices else None
        )
        probe_summary = {
            "max_tokens": probe.get("new_max_tokens"),
            "finish_reason": probe.get("finish_reason"),
            "visible_content_characters": len(content or ""),
        }

    total_cost = sum(
        item["known_estimated_usd"] for item in costs.values()
    )
    missing_usage = sum(
        item["attempted_requests"] - item["requests_with_usage"]
        for item in costs.values()
    )

    payload = read(OUTPUT / "report.json")
    final_passes = {
        row["condition"]: row["all_checks_passed"]
        for row in payload["correctness"]
        if row["output"] == "Tester"
    }

    metadata = {
        "selected_fully_evaluated_tasks": len(selected),
        "original_task_count": 164,
        "excluded_task_count": len(excluded),
        "additional_cases_in_selected_cohort": additional_total,
        "initial_limit": 2048,
        "retry_limit": 8192,
        "maximum_limit_tested": 16384,
        "maximum_limit_scope": "one separate failed-request probe",
        "selection": provenance,
        "excluded_tasks": excluded,
        "final_all_checks_passed_by_condition": final_passes,
        "all_experiment_attempt_costs": costs,
        "known_total_estimated_usd": total_cost,
        "attempts_without_usage": missing_usage,
        "probe": probe_summary,
    }
    runner.save(OUTPUT / "final_report_metadata.json", metadata)
    payload["final_report_metadata"] = metadata
    runner.save(OUTPUT / "report.json", payload)

    esc = lambda value: html.escape(str(value))
    n = len(selected)
    pass_text = "; ".join(
        f"{phase}: {final_passes[phase]}/{n}"
        for phase in runner.PHASES
    )
    excluded_text = ", ".join(
        item["task_id"] for item in excluded
    ) or "None"

    banner = (
        "<section style='border:3px solid #b91c1c;"
        "background:#fff1f2;padding:18px;margin:20px 0;"
        "color:#b91c1c'>"
        "<strong>"
        "IMPORTANT — TOKEN BUDGET AND EVALUATION COVERAGE"
        f"<p>{n} of 164 tasks completed evaluation under every condition. "
        f"The correctness results below use this same {n}-task cohort; "
        f"{len(excluded)} tasks remain excluded because their full "
        "evaluation was unavailable.</p>"
        "<p>The initial output limit was 2,048 tokens per request. "
        "Incomplete tasks were retried at 8,192 tokens. "
        "The maximum limit tested was 16,384 tokens on one separate "
        "failed-request probe; it again returned no visible answer.</p>"
        "<p>Due to the limited API budget, we did not pursue further "
        "token-limit increases. This is an adaptive-budget evaluation, "
        "not a uniform-budget comparison.</p>"
        f"<p>Fully evaluated does not mean passed. Final reviewed-code "
        f"all-check passes: {esc(pass_text)}.</p>"
        "</strong></section>"
    )

    cost_rows = "".join(
        "<tr>"
        f"<td>{esc(name)}</td>"
        f"<td>{item['attempted_requests']}</td>"
        f"<td>{item['requests_with_usage']}</td>"
        f"<td>${item['known_estimated_usd']:.6f}</td>"
        "</tr>"
        for name, item in costs.items()
    )

    notes = (
        "<h2>Total experimental API spending</h2>"
        "<p>The main usage tables cover the selected complete task "
        "attempts only. The spending table below additionally includes "
        "initial failed attempts, higher-budget reruns, excluded tasks, "
        "and the separate 16,384-token probe.</p>"
        "<table><thead><tr><th>Study</th><th>Requests attempted</th>"
        "<th>Requests with usage</th><th>Known estimated USD</th>"
        "</tr></thead><tbody>"
        + cost_rows
        + "</tbody></table>"
        f"<p><strong>Total known estimated charge: "
        f"${total_cost:.6f}.</strong> "
        f"{missing_usage} request attempt(s) lack usage data. "
        "Charges use published standard token rates, include reasoning "
        "tokens within completion usage once, and are not verified billing. "
        "The preliminary model-comparison pilots are not included.</p>"
        "<h2>Excluded tasks and interpretation</h2>"
        f"<p>{esc(excluded_text)}</p>"
        "<p>The selected cohort is conditional on generation completing "
        "under the adaptive policy. Excluding generation failures can "
        "inflate apparent accuracy, so these results must not be presented "
        "as accuracy over all 164 tasks. Each selected task uses one "
        "consistent study for all its conditions. Original studies, "
        "partial evidence and failed responses remain preserved.</p>"
    )

    page_path = OUTPUT / "report.html"
    page = page_path.read_text(encoding="utf-8")
    page = page.replace(
        "<title>DeepSeek midterm evaluation</title>",
        "<title>DeepSeek final matched-cohort evaluation</title>",
        1,
    )
    page = page.replace("<body>", "<body>" + banner, 1)
    page = page.replace("</body>", notes + "</body>")
    page_path.write_text(page, encoding="utf-8")

    print("Fully evaluated tasks:", n, "/ 164")
    print("Excluded tasks:", len(excluded))
    print("Additional checks in selected cohort:", additional_total)
    print("Final all-check passes:", final_passes)
    print(f"Known estimated API charge: ${total_cost:.6f}")
    print("Saved:", page_path)
    print("No API calls or Docker evaluations were made.")


if __name__ == "__main__":
    main()