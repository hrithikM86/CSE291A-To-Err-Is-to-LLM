"""Continue the existing UCSD midterm study with explicit generation failures.

Requires run_ucsd_midterm.py and run_ucsd_pilot.py beside this file.
The original runner and its checkpoint identity are not rewritten.
"""
import copy
import html
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import run_ucsd_midterm as runner

ORIGINAL_EXECUTE = runner.execute
ORIGINAL_REPORT = runner.make_report


class GenerationFailure(BaseException):
    """Escape framework exception wrappers without sending another request."""

    def __init__(self, key, reason, finish_reason):
        self.key = key
        self.reason = reason
        self.finish_reason = finish_reason
        super().__init__(f"{key}: {reason}")


class Requests(runner.Requests):
    """Keep the original journal format and exact-request replay protection."""

    def __enter__(self):
        from openai.resources.chat.completions import AsyncCompletions
        from openai.types.chat import ChatCompletion

        self.original = AsyncCompletions.create
        original = self.original
        journal = self

        def check_response(response, key):
            finish = (
                response.choices[0].finish_reason
                if response.choices else None
            )
            content = (
                response.choices[0].message.content
                if response.choices else None
            )

            if not isinstance(content, str) or not content.strip():
                raise GenerationFailure(
                    key,
                    "No generated text was returned.",
                    finish,
                )

            if finish not in {"stop", "length"}:
                raise GenerationFailure(
                    key,
                    f"Unsupported generation finish reason: {finish!r}.",
                    finish,
                )

            if finish == "length":
                print(
                    f"  WARNING: {key} was truncated. "
                    "Using its saved nonempty content without a retry.",
                    flush=True,
                )

            return response

        async def create(resource, *args, **kwargs):
            role = runner.p.lineage._current_role.get()
            allowed = (
                runner.ROLES
                if journal.phase == "baseline"
                else runner.ROLES[3:]
            )

            if journal.phase not in runner.PHASES or role not in allowed:
                raise runner.StopRun(
                    "Unexpected API request outside the workflow."
                )
            if kwargs.get("model") != runner.MODEL:
                raise runner.StopRun("Unexpected model.")
            if kwargs.get("stream", False):
                raise runner.StopRun(
                    "Streaming is not enabled for this experiment."
                )

            key = f"{journal.task}:{journal.phase}:{role}"
            signature = runner.digest({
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
                    raise runner.StopRun(
                        f"Request changed while resuming {key}. "
                        "Preserve this study; do not alter its hashes."
                    )

                if previous["status"] == "returned":
                    response = ChatCompletion.model_validate(
                        previous["response"]
                    )
                    print(
                        f"  Reusing saved API response: {key}",
                        flush=True,
                    )
                    return check_response(response, key)

                if key not in journal.retry_uncertain:
                    raise runner.StopRun(
                        f"Request outcome is uncertain: {key}. "
                        "Inspect api_journal.json and provider usage. "
                        "Only if you accept another possible charge, use "
                        f"--retry-uncertain {key}"
                    )

                journal.retry_uncertain.remove(key)

            record = {
                "request_sha256": signature,
                "status": "started",
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "requested_model": runner.MODEL,
                "retry_authorised": bool(attempts),
            }
            attempts.append(record)
            journal.persist()

            resource._client.max_retries = 0
            started = time.perf_counter()

            try:
                response = await original(resource, *args, **kwargs)
            except BaseException as exc:
                record.update(
                    status="uncertain",
                    error_type=type(exc).__name__,
                )
                raise runner.StopRun(
                    f"API request interrupted or failed: {key}. "
                    "Its billing outcome may be uncertain; "
                    "it will not be repeated automatically."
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

            return check_response(response, key)

        AsyncCompletions.create = create
        return self


def install_policy(root):
    """Record the continuation code separately from the original identity."""
    path = root / "continuation_policy.json"
    policy = {
        "schema_version": "ucsd-generation-failure-policy/v1",
        "controller_file": Path(__file__).name,
        "controller_sha256": runner.p.baseline.sha(
            Path(__file__).resolve()
        ),
        "original_runner_sha256": runner.p.baseline.sha(
            Path(runner.__file__).resolve()
        ),
        "empty_response": "generation_failure_and_block_remaining_conditions",
        "nonempty_truncated_response": "evaluate_returned_content",
        "token_limit": "unchanged_from_original_study",
        "api_responses": "preserved_without_rewriting",
    }

    if path.exists():
        if runner.read(path) != policy:
            raise runner.StopRun(
                "The continuation policy or controller changed. "
                "Restore the saved version before resuming."
            )
        return

    state_path = root / "study.json"
    if state_path.exists():
        backup = root / "study.before-generation-failure-policy.json"
        if not backup.exists():
            runner.save(backup, runner.read(state_path))

    runner.save(path, policy)


def verify_failed_tasks(root, state):
    """Preserve integrity checks for evaluated phases of failed tasks."""
    journal_path = root / "api_journal.json"
    journal = runner.read(journal_path) if journal_path.exists() else {}

    for task in state.get("generation_failures", {}).values():
        for phase, entry in task["phases"].items():
            if entry.get("generated"):
                runner.verify_generation(
                    root / entry["folder"],
                    entry["generation_hashes"],
                )
            if entry.get("evaluated"):
                runner.evaluation_for(root, task, phase)

        failure = task["generation_failure"]
        history = journal.get(failure["request_key"], [])
        if not history:
            raise runner.StopRun("Generation-failure API evidence is missing.")

        saved = history[-1]
        if (
            saved.get("status") != "returned"
            or runner.digest(saved["response"])
            != failure["response_sha256"]
        ):
            raise runner.StopRun(
                "Recorded generation-failure response changed."
            )


def display_state(state):
    """Include failed tasks in reporting without scheduling them again."""
    result = copy.deepcopy(state)
    active = result["tasks"]
    failed = result.get("generation_failures", {})

    if set(active) & set(failed):
        raise runner.StopRun(
            "A task appears in both active and generation-failure records."
        )

    result["tasks"] = dict(sorted(
        {**active, **failed}.items(),
        key=lambda pair: pair[1]["index"],
    ))

    if all(task["status"] == "completed" for task in active.values()):
        result["status"] = (
            "completed_with_generation_failures"
            if failed else "completed"
        )
    return result


def make_report(root, state, journal):
    visible = display_state(state)
    ORIGINAL_REPORT(root, visible, journal)

    failures = visible.get("generation_failures", {})
    rows = []
    for task_id, task in failures.items():
        failure = task["generation_failure"]
        rows.append({
            "task_id": task_id,
            "phase": failure["phase"],
            "role": failure["role"],
            "finish_reason": failure["finish_reason"],
            "reason": failure["reason"],
            "blocked_conditions": ", ".join(
                failure["blocked_conditions"]
            ),
        })

    runner.save(root / "generation_failures.json", rows)

    payload = runner.read(root / "report.json")
    payload["generation_failures"] = rows
    payload["generation_failure_count"] = len(rows)
    payload["terminal_tasks"] = (
        payload["completed_tasks"] + len(rows)
    )
    runner.save(root / "report.json", payload)

    esc = lambda value: html.escape(str(value))
    body = "".join(
        "<tr>"
        + "".join(
            f"<td>{esc(row[column])}</td>"
            for column in (
                "task_id", "phase", "role", "finish_reason",
                "reason", "blocked_conditions",
            )
        )
        + "</tr>"
        for row in rows
    )
    section = (
        "<h2>Generation failures and blocked conditions</h2>"
        f"<p>Generation-failed tasks: {len(rows)}. "
        f"Tasks with all conditions evaluated: "
        f"{payload['completed_tasks']}. "
        f"Terminal tasks: {payload['terminal_tasks']}/"
        f"{payload['selected_tasks']}.</p>"
        "<p>An empty response is a generation failure, not a failed "
        "Docker check. No replacement solution is invented. "
        "Remaining conditions for that task are blocked and have no "
        "test outcome. They are not included in evaluated-task counts. "
        "All selected tasks remain visible in the report. "
        "Recovery eligibility cannot be established when the required "
        "baseline/injected final artifact is unavailable.</p>"
        "<p>Nonempty responses ending with <code>length</code> are "
        "evaluated as returned. Token limits are unchanged. "
        "Original API responses and their usage remain in the journal, "
        "including responses producing no visible code.</p>"
        "<table><thead><tr><th>Task</th><th>Phase</th><th>Role</th>"
        "<th>Finish reason</th><th>Reason</th><th>Blocked conditions</th>"
        "</tr></thead><tbody>"
        + body + "</tbody></table>"
    )

    path = root / "report.html"
    page = path.read_text(encoding="utf-8")
    page = page.replace(
        "Completed tasks:",
        "Tasks with all conditions evaluated:",
        1,
    )
    page = page.replace("</body>", section + "</body>")
    path.write_text(page, encoding="utf-8")


def record_failure(root, failure):
    state_path = root / "study.json"
    state = runner.read(state_path)
    index_text, phase, role = failure.key.split(":")
    task_id = f"HumanEval/{int(index_text)}"

    if task_id not in state["tasks"]:
        raise runner.StopRun(
            "Cannot associate generation failure with an active task."
        )

    task = state["tasks"].pop(task_id)
    journal = runner.read(root / "api_journal.json")
    response = journal[failure.key][-1]["response"]

    # Conditions already evaluated remain in the task's evidence.
    blocked = [
        name for name in runner.PHASES
        if not task["phases"].get(name, {}).get("evaluated")
    ]
    task["status"] = "generation_failed"
    task["generation_failure"] = {
        "request_key": failure.key,
        "phase": phase,
        "role": role,
        "reason": failure.reason,
        "finish_reason": failure.finish_reason,
        "response_sha256": runner.digest(response),
        "blocked_conditions": blocked,
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
    }

    state.setdefault("generation_failures", {})[task_id] = task
    state["status"] = "paused"
    runner.save(state_path, state)

    print(
        f"\nRecorded generation failure: {task_id}, {phase}, {role}.",
        flush=True,
    )
    print(
        "Saved response and cost retained. "
        "Remaining conditions for this task are blocked.",
        flush=True,
    )
    make_report(root, state, Requests(root, []))
    return state


def finish_status(root):
    path = root / "study.json"
    state = runner.read(path)
    if all(
        task["status"] == "completed"
        for task in state["tasks"].values()
    ):
        state["status"] = (
            "completed_with_generation_failures"
            if state.get("generation_failures")
            else "completed"
        )
        runner.save(path, state)
    make_report(root, state, Requests(root, []))


def execute(args, root):
    install_policy(root)
    remaining = args.max_tasks

    while True:
        state_path = root / "study.json"
        before = runner.read(state_path) if state_path.exists() else None
        if before is not None:
            verify_failed_tasks(root, before)

        completed_before = (
            sum(
                task["status"] == "completed"
                for task in before["tasks"].values()
            )
            if before is not None else 0
        )

        invocation = copy.copy(args)
        invocation.max_tasks = remaining

        try:
            ORIGINAL_EXECUTE(invocation, root)
        except GenerationFailure as failure:
            state = record_failure(root, failure)

            if remaining is not None:
                completed_after = sum(
                    task["status"] == "completed"
                    for task in state["tasks"].values()
                )
                remaining -= (
                    completed_after - completed_before + 1
                )
                if remaining <= 0:
                    finish_status(root)
                    return

            # Continue other tasks with unchanged experiment settings.
            continue
        else:
            finish_status(root)
            return


if __name__ == "__main__":
    runner.Requests = Requests
    runner.make_report = make_report
    runner.execute = execute
    runner.main()