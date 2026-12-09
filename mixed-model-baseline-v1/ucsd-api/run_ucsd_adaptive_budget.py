"""Retry incomplete tasks at 8192 tokens and build an adaptive-budget report.

Original study files are read, never rewritten.
Each selected task is rerun from baseline so its dependencies remain consistent.
"""
import argparse
import copy
import fcntl
import json
import os
from pathlib import Path
from types import SimpleNamespace

import yaml

import continue_ucsd_midterm_v2 as continuation

runner = continuation.runner
BUDGET = 8192

ORIGINAL_SAVE = runner.save
ORIGINAL_YAML_LOAD = yaml.safe_load


def task_records(state):
    active = state.get("tasks", {})
    failed = state.get("generation_failures", {})
    if set(active) & set(failed):
        raise runner.StopRun("Duplicate active and failed task records.")
    return {**active, **failed}


def absolute_task(task, study_root):
    """Adapt paths in a report copy without changing saved task evidence."""
    result = copy.deepcopy(task)
    for entry in result["phases"].values():
        entry["folder"] = str(
            (study_root / entry["folder"]).resolve()
        )
    return result


def usage_totals(records):
    result = {
        "attempted_requests": 0,
        "requests_with_usage": 0,
        "known_input_tokens": 0,
        "known_output_tokens": 0,
        "known_estimated_usd": 0.0,
    }
    for attempts in records.values():
        for attempt in attempts:
            result["attempted_requests"] += 1
            usage = (
                (attempt.get("response") or {}).get("usage") or {}
            )
            prompt = usage.get("prompt_tokens")
            completion = usage.get("completion_tokens")
            if prompt is None or completion is None:
                continue

            result["requests_with_usage"] += 1
            result["known_input_tokens"] += prompt
            result["known_output_tokens"] += completion
            result["known_estimated_usd"] += (
                prompt * runner.INPUT_RATE
                + completion * runner.OUTPUT_RATE
            ) / 1_000_000
    return result


def build_combined(
    source, output, source_state, source_journal, retry_state, retry_journal
):
    original_tasks = task_records(source_state)
    retries = task_records(retry_state)
    completed = {}
    failed = {}
    provenance = {}

    for task_id, original in original_tasks.items():
        retry = retries.get(task_id)
        retry_started = bool(
            retry
            and (
                retry["phases"]
                or retry["status"] != "not_started"
            )
        )

        if retry_started:
            chosen = retry
            study_root = output
            budget = BUDGET
        else:
            chosen = original
            study_root = source
            budget = source_state["identity"]["settings"]["max_token"]

        chosen = absolute_task(chosen, study_root)
        if chosen["status"] == "generation_failed":
            failed[task_id] = chosen
        else:
            completed[task_id] = chosen

        provenance[task_id] = {
            "study": str(study_root),
            "max_token": budget,
            "status": chosen["status"],
        }

    # Count the actual requests from both studies, including discarded
    # low-budget attempts. Cached responses are not new journal attempts.
    combined_records = {
        key: list(attempts)
        for key, attempts in source_journal.items()
    }
    for key, attempts in retry_journal.records.items():
        combined_records.setdefault(key, []).extend(attempts)

    state = {
        "status": "adaptive_budget_evaluation",
        "additional_cases": source_state["additional_cases"],
        "tasks": completed,
        "generation_failures": failed,
    }
    report_root = output / "combined-report"
    report_root.mkdir(parents=True, exist_ok=True)

    continuation.previous.make_report(
        report_root,
        state,
        SimpleNamespace(records=combined_records),
    )

    budget_summary = {
        "policy": (
            "2048-token initial study; whole incomplete tasks retried "
            "at 8192 tokens. One study supplies all conditions for a task."
        ),
        "original_study": {
            "path": str(source),
            "usage": usage_totals(source_journal),
        },
        "higher_budget_study": {
            "path": str(output),
            "usage": usage_totals(retry_journal.records),
        },
        "selected_task_sources": provenance,
    }
    ORIGINAL_SAVE(
        report_root / "adaptive_budget_sources.json",
        budget_summary,
    )

    report_json = runner.read(report_root / "report.json")
    report_json["adaptive_budget"] = budget_summary
    ORIGINAL_SAVE(report_root / "report.json", report_json)

    original_count = sum(
        record["study"] == str(source)
        for record in provenance.values()
    )
    retry_count = len(provenance) - original_count

    page_path = report_root / "report.html"
    page = page_path.read_text(encoding="utf-8")
    page = page.replace(
        "<h1>DeepSeek: midterm evaluation</h1>",
        "<h1>DeepSeek: adaptive-budget midterm evaluation</h1>",
        1,
    )
    note = (
        "<h2>Adaptive-budget interpretation</h2>"
        "<p>The original 2048-token study is preserved. "
        "Incomplete tasks are rerun from baseline at 8192 tokens; "
        "the combined report does not mix conditions from different "
        "attempts of the same task.</p>"
        f"<p>Currently selected from original study: {original_count} "
        f"tasks; selected from retry study: {retry_count} tasks. "
        "An unfinished retry is shown as partial, not as a successful "
        "evaluation. Unstarted retries retain their original evidence.</p>"
        "<p><b>This is an adaptive task-retry evaluation, not a uniform "
        "2048-token or uniform 8192-token experiment.</b> "
        "Costs include both initial and retry requests, including initial "
        "responses that did not produce usable output. Missing usage "
        "and uncertain requests can still hide charges.</p>"
        "<p>Task provenance and separate budget cost totals are saved in "
        "<code>adaptive_budget_sources.json</code>.</p>"
    )
    page = page.replace("</body>", note + "</body>")
    page_path.write_text(page, encoding="utf-8")
    print("Combined report:", page_path, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=runner.ROOT / "runs/ucsd-deepseek-midterm",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=runner.ROOT / "runs/ucsd-deepseek-midterm-8192",
    )
    parser.add_argument("--max-tasks", type=int)
    parser.add_argument("--report-only", action="store_true")
    parser.add_argument(
        "--retry-uncertain",
        action="append",
        default=[],
        metavar="TASK:PHASE:ROLE",
    )
    args = parser.parse_args()

    source = args.source.resolve()
    output = args.output.resolve()

    if source == output:
        parser.error("Source and higher-budget output must be separate.")
    if not output.is_relative_to(runner.ROOT / "runs"):
        parser.error("Output must be beneath the project's runs/ directory.")
    if args.max_tasks is not None and args.max_tasks < 1:
        parser.error("--max-tasks must be positive.")

    source_state = runner.read(source / "study.json")
    source_journal = runner.read(source / "api_journal.json")
    originals = task_records(source_state)

    if len(originals) != 164:
        parser.error("Expected 164 original task records.")

    # Do not treat genuinely unstarted tasks as generation failures.
    if any(
        task["status"] != "completed"
        for task in source_state["tasks"].values()
    ):
        parser.error(
            "The source still contains unfinished active tasks. "
            "Finish or inspect that study first."
        )

    selected = set(source_state.get("generation_failures", {}))
    if not selected:
        parser.error("The source has no recorded generation failures.")

    output.mkdir(parents=True, exist_ok=True)

    policy = {
        "schema_version": "adaptive-whole-task-budget/v1",
        "controller_file": Path(__file__).name,
        "controller_sha256": runner.p.baseline.sha(
            Path(__file__).resolve()
        ),
        "source_study": str(source),
        "source_study_sha256": runner.p.baseline.sha(
            source / "study.json"
        ),
        "source_api_journal_sha256": runner.p.baseline.sha(
            source / "api_journal.json"
        ),
        "selected_tasks": sorted(
            selected, key=lambda task: originals[task]["index"]
        ),
        "max_token": BUDGET,
        "retry_scope": "whole_task_all_six_conditions",
        "original_study_modified": False,
    }

    with (output / ".run.lock").open("a") as lock:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("The higher-budget study is already running.")

        policy_path = output / "adaptive_budget_policy.json"
        if policy_path.exists():
            if runner.read(policy_path) != policy:
                raise runner.StopRun(
                    "Source evidence or adaptive controller changed. "
                    "Restore the saved versions before resuming."
                )
        else:
            if (output / "study.json").exists():
                raise runner.StopRun(
                    "Output contains a study without the expected "
                    "adaptive-budget policy. Choose a new output."
                )
            ORIGINAL_SAVE(policy_path, policy)

        def report(root, state, journal):
            continuation.make_report(root, state, journal)
            if root.resolve() == output:
                build_combined(
                    source, output, source_state, source_journal,
                    state, journal,
                )

        if args.report_only:
            state = runner.read(output / "study.json")
            report(output, state, runner.Requests(output, []))
            return

        if not os.environ.get("OPENAI_API_KEY"):
            parser.error("OPENAI_API_KEY is missing.")
        if (
            os.environ.get("OPENAI_BASE_URL", "").rstrip("/")
            != runner.p.ENDPOINT
        ):
            parser.error(f"Set OPENAI_BASE_URL to {runner.p.ENDPOINT}.")

        def load_with_budget(value, *positional, **keywords):
            data = ORIGINAL_YAML_LOAD(value, *positional, **keywords)
            if (
                isinstance(data, dict)
                and isinstance(data.get("llm"), dict)
                and set(data.get("role_models", {})) == set(runner.ROLES)
            ):
                data = copy.deepcopy(data)
                data["llm"]["max_token"] = BUDGET
            return data

        state_path = output / "study.json"

        def save_selected(path, value):
            path = Path(path)
            if (
                path.resolve() == state_path
                and not state_path.exists()
                and isinstance(value, dict)
                and value.get("schema_version") == "ucsd-midterm/v1"
            ):
                # Modify the new study's initial in-memory selection too,
                # so the original execution loop schedules only these tasks.
                value["tasks"] = {
                    task_id: task
                    for task_id, task in value["tasks"].items()
                    if task_id in selected
                }
                value["additional_cases"] = sum(
                    len(runner.p.load_suite(task["index"])["cases"])
                    for task in value["tasks"].values()
                )
                value["adaptive_budget_policy_file"] = policy_path.name

            if (
                path.resolve() == state_path
                and isinstance(value, dict)
                and "identity" in value
                and value["identity"]["settings"]["max_token"] != BUDGET
            ):
                raise runner.StopRun(
                    "Effective model settings did not use the requested budget."
                )
            return ORIGINAL_SAVE(path, value)

        runner.Requests = continuation.previous.Requests
        runner.make_report = report
        runner.save = save_selected
        yaml.safe_load = load_with_budget

        invocation = SimpleNamespace(
            output=output,
            max_tasks=args.max_tasks,
            retry_uncertain=args.retry_uncertain,
            report_only=False,
        )

        print(
            f"Selected {len(selected)} incomplete tasks for whole-task "
            f"retries at {BUDGET} output tokens.",
            flush=True,
        )

        try:
            continuation.execute(invocation, output)
        finally:
            runner.save = ORIGINAL_SAVE
            yaml.safe_load = ORIGINAL_YAML_LOAD


if __name__ == "__main__":
    main()