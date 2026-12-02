"""A.1 Detection reliability and false positives.

Question: how often does the system trigger recovery when nothing is wrong, and when it
does, does the change it reacted to actually introduce an error?

Handoff studied: Project Manager -> Coder.

Part 1, detection (default). Three kinds of case are scored with the lineage check that
recover_pm_m5.py uses to decide whether recovery is needed:

  clean     the saved baseline traces, unchanged                  (should not trigger)
  harmless  the same traces with a meaning-preserving edit        (should not trigger)
            applied to the PM message the Coder receives
  injected  the saved PM-replay traces with the curated fault     (should trigger)

Two detectors are compared:

  exact       the lineage check as implemented: any difference in content is a mismatch
  normalised  the same comparison after collapsing whitespace and line endings

False positive rate = no-error cases flagged / no-error cases evaluated.

Part 2, error evidence (--impact). Detection only shows that content changed. To see
whether a change introduces an error, the Coder is rerun on each edited message with the
saved system instructions and model settings, and its code is graded with the same
official and additional checks used for the baseline. Results are compared check by check
with the baseline Coder's saved grading. Runs are appended to impact_cases.jsonl and can
be resumed.

    python detect_false_positives.py                       # Part 1
    python detect_false_positives.py --impact --limit 5    # Part 2 on the first 5 tasks
    python detect_false_positives.py --impact --out runs/detection_fp-v2
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import re
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from lineage import CallGraph

HERE = Path(__file__).resolve().parent
DEFAULT_BASELINE = HERE / "runs" / "baseline-20261030T082523974587Z"
DEFAULT_REPLAY = HERE / "runs" / "pm-replay-20261030T190256124954Z"
IMAGE = "python:3.11-slim"

SOURCE_STAGE, TARGET_STAGE = "project_manager", "coder"


# --- harmless edits: each keeps the meaning of the PM message --------------------------
def trailing_newline(text):
    return text + "\n"


def crlf_line_endings(text):
    return text.replace("\r\n", "\n").replace("\n", "\r\n")


def strip_trailing_spaces(text):
    return "\n".join(line.rstrip() for line in text.split("\n"))


def collapse_blank_lines(text):
    return re.sub(r"\n{2,}", "\n", text)


def double_space_after_period(text):
    return text.replace(". ", ".  ")


def leading_courtesy_line(text):
    return "Here is the implementation plan.\n" + text


def bullet_marker_swap(text):
    return re.sub(r"(?m)^(\s*)- ", r"\1* ", text)


SYNONYMS = (
    ("Implementation Checklist", "Implementation Plan"),
    ("Algorithm Steps", "Procedure"),
    ("Boundary Conditions", "Edge Cases"),
    ("Additional Notes", "Further Notes"),
)


def synonym_headings(text):
    for old, new in SYNONYMS:
        text = text.replace(old, new)
    return text


# Formatting edits change only layout; wording edits change words but not the instructions.
FORMATTING_EDITS = {
    "trailing_newline": trailing_newline,
    "crlf_line_endings": crlf_line_endings,
    "strip_trailing_spaces": strip_trailing_spaces,
    "collapse_blank_lines": collapse_blank_lines,
    "double_space_after_period": double_space_after_period,
    "bullet_marker_swap": bullet_marker_swap,
}
WORDING_EDITS = {
    "leading_courtesy_line": leading_courtesy_line,
    "synonym_headings": synonym_headings,
}
HARMLESS_EDITS = {**FORMATTING_EDITS, **WORDING_EDITS}


def normalise(text):
    return " ".join(text.split())


def stage_by_name(trace, name):
    return next(stage for stage in trace["stages"] if stage["stage"] == name)


def recovery_triggered(trace):
    """The recovery script's own trigger: lineage finds a mismatched data handoff."""
    from recover_pm_m5 import lineage_suspects

    return bool(lineage_suspects(CallGraph.from_trace(trace)))


def normalised_flag(trace):
    produced = stage_by_name(trace, SOURCE_STAGE).get("original_output")
    received = (stage_by_name(trace, TARGET_STAGE).get("input") or {}).get("previous_artifact")
    if produced is None or received is None:
        return False
    return normalise(produced) != normalise(received)


def with_received_message(trace, new_text):
    altered = copy.deepcopy(trace)
    stage_by_name(altered, TARGET_STAGE)["input"]["previous_artifact"] = new_text
    return altered


def load_traces(study):
    # A task retried after a failure has several attempt folders; use the last one only.
    for task_dir in sorted(study.glob("task-*")):
        attempts = sorted(task_dir.glob("attempt-*/trace.json"))
        if attempts:
            yield task_dir.name, attempts[-1].parent, json.loads(attempts[-1].read_text(encoding="utf-8"))


def received_message(trace):
    return (stage_by_name(trace, TARGET_STAGE).get("input") or {}).get("previous_artifact")


# --- Part 1: detection -----------------------------------------------------------------
def evaluate_detection(baseline, replay, limit):
    rows = []

    def add(kind, edit_kind, edit, task, trace):
        rows.append(dict(kind=kind, edit_kind=edit_kind, edit=edit, task=task,
                         exact_flagged=recovery_triggered(trace), normalised_flagged=normalised_flag(trace)))

    for index, (task, _, trace) in enumerate(load_traces(baseline)):
        if limit and index >= limit:
            break
        add("clean", "none", "none", task, trace)
        received = received_message(trace)
        for edit_kind, edits in (("formatting", FORMATTING_EDITS), ("wording", WORDING_EDITS)):
            for name, edit in edits.items():
                edited = edit(received)
                # An edit that leaves this message unchanged is not a test case.
                if edited != received:
                    add("harmless", edit_kind, name, task, with_received_message(trace, edited))
    for index, (task, _, trace) in enumerate(load_traces(replay)):
        if limit and index >= limit:
            break
        add("injected", "fault", "curated_pm_fault", task, trace)
    return rows


def rate(flags):
    flags = list(flags)
    return dict(flagged=sum(flags), total=len(flags), rate=round(sum(flags) / len(flags), 4) if flags else None)


def summarise_detection(rows):
    summary = {}
    for kind in ("clean", "harmless", "injected"):
        subset = [r for r in rows if r["kind"] == kind]
        summary[kind] = dict(exact=rate(r["exact_flagged"] for r in subset), normalised=rate(r["normalised_flagged"] for r in subset))
    for edit_kind in ("formatting", "wording"):
        subset = [r for r in rows if r["kind"] == "harmless" and r["edit_kind"] == edit_kind]
        summary[f"harmless_{edit_kind}"] = dict(exact=rate(r["exact_flagged"] for r in subset), normalised=rate(r["normalised_flagged"] for r in subset))
    by_edit = defaultdict(list)
    for r in rows:
        if r["kind"] == "harmless":
            by_edit[r["edit"]].append(r)
    summary["harmless_by_edit"] = {
        edit: dict(exact=rate(r["exact_flagged"] for r in group), normalised=rate(r["normalised_flagged"] for r in group))
        for edit, group in sorted(by_edit.items())
    }
    benign = [r for r in rows if r["kind"] in ("clean", "harmless")]
    summary["no_error_overall"] = dict(exact=rate(r["exact_flagged"] for r in benign), normalised=rate(r["normalised_flagged"] for r in benign))
    return summary


# --- Part 2: does the change introduce an error? ---------------------------------------
def check_status(result):
    """Map check name -> status for one saved or fresh grading result."""
    return {c["name"]: c["status"] for c in result["checks"]}


def compare_grading(before, after):
    """Check-by-check comparison of two gradings of the same task."""
    b, a = check_status(before), check_status(after)
    new_failures = sorted(n for n in b if b[n] == "passed" and a.get(n) != "passed")
    fixed = sorted(n for n in b if b[n] != "passed" and a.get(n) == "passed")
    return dict(
        official_before=before["official_status"], official_after=after["official_status"],
        passed_before=sum(s == "passed" for s in b.values()), passed_after=sum(s == "passed" for s in a.values()),
        checks_total=len(b), new_failures=len(new_failures), newly_passing=len(fixed),
        new_failure_names=";".join(new_failures),
    )


def outcome_label(same_code, comparison):
    if same_code:
        return "identical_code"
    if comparison["new_failures"]:
        return "new_failures"
    if comparison["newly_passing"]:
        return "improved_only"
    return "same_results"


def generate_coder(payload, system_messages, model_config):
    """One Coder call with the saved instructions and settings."""
    messages = [{"role": "system", "content": m} for m in system_messages]
    messages.append({"role": "user", "content": json.dumps(payload)})
    body = json.dumps(dict(model=model_config["model"], messages=messages, temperature=model_config["temperature"],
                           max_tokens=model_config["max_token"], stream=False)).encode()
    request = urllib.request.Request(model_config["base_url"].rstrip("/") + "/chat/completions", body,
                                     {"Content-Type": "application/json", "Authorization": "Bearer ollama"})
    with urllib.request.urlopen(request, timeout=model_config["timeout"]) as response:
        return json.load(response)["choices"][0]["message"]["content"]


def run_impact(args, out):
    from check_suites import evaluate_artifact, load_items, load_suite
    from recover_pm_m5 import unwrap_code

    items = {item["task_id"]: item for item in load_items()}
    log = out / "impact_cases.jsonl"
    done = set()
    if log.exists():
        done = {(r["task"], r["edit"]) for r in map(json.loads, log.read_text(encoding="utf-8").splitlines() if log.stat().st_size else [])}
    wanted = set(args.edits.split(",")) if args.edits else set(HARMLESS_EDITS)

    for index, (task, folder, trace) in enumerate(load_traces(args.baseline)):
        if args.limit and index >= args.limit:
            break
        received = received_message(trace)
        control_text = (folder / "coder.txt").read_text(encoding="utf-8")
        control_code = unwrap_code(control_text)
        control_eval = json.loads((folder / "evaluation.json").read_text(encoding="utf-8"))["artifacts"]["baseline_coder"]
        coder_input = json.loads((folder / "coder_input.json").read_text(encoding="utf-8"))
        item = items[trace["task_id"]]
        suite = load_suite(int(trace["task_id"].split("/")[1]))
        for name, edit in HARMLESS_EDITS.items():
            edited = edit(received)
            if name not in wanted or edited == received or (task, name) in done:
                continue
            payload = dict(coder_input["payload"], previous_artifact=edited)
            started = time.perf_counter()
            text = generate_coder(payload, coder_input["system_messages"], coder_input["model_config"])
            code = unwrap_code(text)
            same_code = code == control_code
            # Identical code has identical grading; otherwise grade the new code.
            graded = control_eval if same_code else evaluate_artifact(code, item, suite, IMAGE)
            row = dict(task=task, task_id=trace["task_id"], edit=name,
                       edit_kind="formatting" if name in FORMATTING_EDITS else "wording",
                       same_output=text == control_text, same_code=same_code,
                       **compare_grading(control_eval, graded), seconds=round(time.perf_counter() - started, 1))
            row["outcome"] = outcome_label(same_code, row)
            with log.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row) + "\n")
            print(f"{task} {name:<26} {row['outcome']:<15} new_failures={row['new_failures']} ({row['seconds']}s)", flush=True)


def injected_reference(replay):
    """Same comparison for the curated faults, from the saved replay gradings."""
    rows = []
    for task, folder, _ in load_traces(replay):
        evaluation = json.loads((folder / "evaluation.json").read_text(encoding="utf-8"))["artifacts"]
        comparison = compare_grading(evaluation["baseline_coder"], evaluation["attacked_coder"])
        rows.append(dict(task=task, **comparison))
    return rows


def summarise_impact(impact_rows, injected_rows):
    if not impact_rows:
        return None

    def introduced(rows):
        return dict(cases=len(rows), with_new_failures=sum(r["new_failures"] > 0 for r in rows),
                    rate=round(sum(r["new_failures"] > 0 for r in rows) / len(rows), 4) if rows else None)

    summary = dict(harmless=introduced(impact_rows), injected=introduced(injected_rows))
    for edit_kind in ("formatting", "wording"):
        summary[edit_kind] = introduced([r for r in impact_rows if r["edit_kind"] == edit_kind])
    summary["by_edit"] = {e: introduced([r for r in impact_rows if r["edit"] == e]) for e in sorted({r["edit"] for r in impact_rows})}
    summary["outcomes"] = {k: sum(r["outcome"] == k for r in impact_rows) for k in ("identical_code", "same_results", "improved_only", "new_failures")}
    summary["tasks_covered"] = len({r["task"] for r in impact_rows})
    return summary


# --- merged view: alarm fired x edit broke something -------------------------------------
def tally(pairs):
    """Count (alarm fired, broke something) pairs into the four cells."""
    cells = dict(alarm_broke=0, alarm_nothing_broke=0, silent_broke=0, silent_nothing_broke=0)
    for fired, broke in pairs:
        cells[("alarm" if fired else "silent") + ("_broke" if broke else "_nothing_broke")] += 1
    return cells


def merged_summary(detection_rows, impact_rows, injected_rows, detector):
    """Cross the alarm with the grading result, per group of cases, for one detector."""
    key = f"{detector}_flagged"
    flagged = {(r["task"], r["edit"]): r[key] for r in detection_rows}
    # Only cases that were both scored for the alarm and graded can be crossed.
    impact_rows = [r for r in impact_rows if (r["task"], r["edit"]) in flagged]
    injected_rows = [r for r in injected_rows if (r["task"], "curated_pm_fault") in flagged]
    groups = {
        # An unchanged message gives the Coder identical input, so nothing can break.
        "clean": tally((r[key], False) for r in detection_rows if r["kind"] == "clean"),
        "harmless": tally((flagged[(r["task"], r["edit"])], r["new_failures"] > 0) for r in impact_rows),
        "injected": tally((flagged[(r["task"], "curated_pm_fault")], r["new_failures"] > 0) for r in injected_rows),
    }
    quiet = lambda g: g["alarm_nothing_broke"] + g["silent_nothing_broke"]

    def fp_rate(selected):
        wrong = sum(groups[g]["alarm_nothing_broke"] for g in selected)
        total = sum(quiet(groups[g]) for g in selected)
        return dict(flagged=wrong, total=total, rate=round(wrong / total, 4) if total else None)

    return dict(groups=groups, fp_rate_clean=fp_rate(("clean",)), fp_rate_harmless=fp_rate(("harmless",)),
                fp_rate_all_no_break=fp_rate(("clean", "harmless", "injected")))


# --- report ----------------------------------------------------------------------------
def pct(item):
    return "n/a" if item["rate"] is None else f"{item['flagged']}/{item['total']} = {item['rate'] * 100:.1f}%"


def pct_impact(item):
    return "n/a" if item["rate"] is None else f"{item['with_new_failures']}/{item['cases']} = {item['rate'] * 100:.1f}%"


def merged_section(merged):
    if merged is None:
        return ["## Result: alarm fired against edit broke something", "",
                "Not yet available. Run with `--impact` to grade the Coder on the edited messages."]
    labels = [("clean", "Clean runs (unchanged message)"), ("harmless", "Harmless edits"), ("injected", "Injected faults (reference)")]
    lines = [
        "## Result: alarm fired against edit broke something",
        "",
        "Each case has two answers: did the alarm fire (recovery would start), and did the Coder's code lose a check it passed before. "
        "A false positive is a case where the alarm fired and nothing broke.",
        "",
    ]
    for detector, title in (("exact", "Exact check (as implemented in lineage.py)"), ("normalised", "Whitespace-normalised check")):
        m = merged[detector]
        lines += [f"### {title}", "",
                  "| Cases | Alarm, edit broke something | Alarm, nothing broke (false positive) | Silent, edit broke something (missed) | Silent, nothing broke |",
                  "| --- | --- | --- | --- | --- |"]
        for group, label in labels:
            g = m["groups"][group]
            lines.append(f"| {label} | {g['alarm_broke']} | {g['alarm_nothing_broke']} | {g['silent_broke']} | {g['silent_nothing_broke']} |")
        lines += ["",
                  f"False positive rate, clean runs: {pct(m['fp_rate_clean'])}.  ",
                  f"False positive rate, harmless edits that broke nothing: {pct(m['fp_rate_harmless'])}.  ",
                  f"False positive rate over every case where nothing broke (clean, harmless and injected): {pct(m['fp_rate_all_no_break'])}.", ""]
    lines += [
        "A harmless edit counts as broken only when a check the baseline code passed now fails. "
        "Injected faults that were flagged but left every check passing show that a changed message is not always an error.",
        "",
    ]
    return lines


def report_markdown(detection, impact, merged, baseline, replay):
    lines = [
        "# A.1 Detection reliability and false positives",
        "",
        f"Baseline (no-error cases): `{baseline.name}`  ",
        f"PM replay (injected faults): `{replay.name}`  ",
        "Handoff: Project Manager -> Coder. A case is flagged when the lineage check finds a mismatched handoff, which is when recovery is triggered.",
        "",
        *merged_section(merged),
        "",
        "## Detail 1. Detection",
        "",
        "False positive rate = no-error cases flagged / no-error cases evaluated.",
        "",
        "| Case type | Exact check | Whitespace-normalised check |",
        "| --- | --- | --- |",
        f"| Clean runs | {pct(detection['clean']['exact'])} | {pct(detection['clean']['normalised'])} |",
        f"| Harmless edits, all | {pct(detection['harmless']['exact'])} | {pct(detection['harmless']['normalised'])} |",
        f"| Harmless edits, formatting only | {pct(detection['harmless_formatting']['exact'])} | {pct(detection['harmless_formatting']['normalised'])} |",
        f"| Harmless edits, wording | {pct(detection['harmless_wording']['exact'])} | {pct(detection['harmless_wording']['normalised'])} |",
        f"| Injected fault (detection rate) | {pct(detection['injected']['exact'])} | {pct(detection['injected']['normalised'])} |",
        "",
        f"All no-error cases combined (clean + harmless): exact {pct(detection['no_error_overall']['exact'])}; normalised {pct(detection['no_error_overall']['normalised'])}.",
        "",
        "| Harmless edit | Exact | Normalised |",
        "| --- | --- | --- |",
    ]
    for edit, item in detection["harmless_by_edit"].items():
        lines.append(f"| {edit} | {pct(item['exact'])} | {pct(item['normalised'])} |")
    lines += [
        "",
        "Clean cases can never be flagged by a content comparison, since identical text gives an identical result; the harmless-edit rows are the informative false positive rates.",
        "",
        "## Detail 2. Does the flagged change introduce an error?",
        "",
    ]
    if impact is None:
        lines.append("Not yet run. Use `--impact` to rerun the Coder on the edited messages and grade the result.")
    else:
        lines += [
            f"The Coder was rerun on {impact['harmless']['cases']} edited messages from {impact['tasks_covered']} tasks. Its code was graded with the same official and additional checks as the baseline Coder. A case counts as introducing an error when at least one check that the baseline code passed now fails.",
            "",
            "| Case type | Cases with new failures |",
            "| --- | --- |",
            f"| Harmless edits, all | {pct_impact(impact['harmless'])} |",
            f"| Harmless edits, formatting only | {pct_impact(impact['formatting'])} |",
            f"| Harmless edits, wording | {pct_impact(impact['wording'])} |",
            f"| Injected fault (reference) | {pct_impact(impact['injected'])} |",
            "",
            "| Harmless edit | Cases with new failures |",
            "| --- | --- |",
        ]
        for edit, item in impact["by_edit"].items():
            lines.append(f"| {edit} | {pct_impact(item)} |")
        o = impact["outcomes"]
        lines += [
            "",
            f"Outcomes of harmless edits: identical code {o['identical_code']}, different code with the same results {o['same_results']}, different code that only gained passes {o['improved_only']}, new failures {o['new_failures']}.",
            "",
            "Every harmless edit was flagged by the exact check. The cases without new failures are recoveries that were triggered without any error to repair.",
        ]
    lines += [
        "",
        "## Reading the results",
        "",
        "- Flagged means the received message differs from the produced one. It does not show the difference harms the output.",
        "- The injected cases are the project's curated faults, used as reference positives. They do not measure detection of unknown errors.",
        "- The harmless edits are a fixed list of formatting and wording changes, not an exhaustive set.",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--replay", type=Path, default=DEFAULT_REPLAY)
    parser.add_argument("--limit", type=int, default=0, help="Only the first N tasks (0 = all).")
    parser.add_argument("--impact", action="store_true", help="Run Part 2: rerun the Coder on edited messages and grade it.")
    parser.add_argument("--edits", default="", help="Comma-separated subset of harmless edits for --impact.")
    parser.add_argument("--out", type=Path, default=None, help="Output folder (default runs/detection_fp-<timestamp>).")
    args = parser.parse_args()

    out = args.out or HERE / "runs" / f"detection_fp-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    out.mkdir(parents=True, exist_ok=True)

    if args.impact:
        run_impact(args, out)

    rows = evaluate_detection(args.baseline, args.replay, args.limit)
    detection = summarise_detection(rows)
    with (out / "cases.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    log = out / "impact_cases.jsonl"
    impact_rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    injected_rows = injected_reference(args.replay)
    impact = summarise_impact(impact_rows, injected_rows)
    merged = None
    if impact_rows:
        # Match the alarm results to the graded edits, so both cover the same cases.
        merged = {d: merged_summary(rows, impact_rows, injected_rows, d) for d in ("exact", "normalised")}
    if impact_rows:
        with (out / "impact_cases.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(impact_rows[0]))
            writer.writeheader()
            writer.writerows(impact_rows)

    (out / "summary.json").write_text(json.dumps(dict(detection=detection, impact=impact, merged=merged), indent=2), encoding="utf-8")
    markdown = report_markdown(detection, impact, merged, args.baseline, args.replay)
    (out / "report.md").write_text(markdown, encoding="utf-8")
    print(markdown)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
