"""A.1: detection reliability and false positives, used by run_pm_replay.py.

For each task three kinds of case are recorded:

  clean     the saved baseline run, nothing changed      an alarm is a false positive
  fault     the injected PM message                      an alarm is correct
  harmless  a PM message changed without changing its meaning (--harmless)
            an alarm is a false positive unless the change made a test fail

An alarm means lineage found a changed Project Manager message, which is what
triggers recovery. A test is newly failing when the baseline final program
passed it and the new final program does not.
"""
import csv
import json
import re

from lineage import CallGraph
from recover_pm_m5 import lineage_suspects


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


def bullet_marker_swap(text):
    return re.sub(r"(?m)^(\s*)- ", r"\1* ", text)


def leading_courtesy_line(text):
    return "Here is the implementation plan.\n" + text


def synonym_headings(text):
    for old, new in (("Implementation Checklist", "Implementation Plan"), ("Algorithm Steps", "Procedure"),
                     ("Boundary Conditions", "Edge Cases"), ("Additional Notes", "Further Notes")):
        text = text.replace(old, new)
    return text


EDITS = {
    edit.__name__: edit
    for edit in (trailing_newline, crlf_line_endings, strip_trailing_spaces, collapse_blank_lines,
                 double_space_after_period, bullet_marker_swap, leading_courtesy_line, synonym_headings)
}


def parse_edits(value):
    """--harmless value: empty, 'all' or a comma-separated list."""
    if not value:
        return []
    names = list(EDITS) if value == "all" else [name.strip() for name in value.split(",")]
    if len(names) != len(set(names)):
        raise ValueError("Harmless edit names must not be repeated.")
    unknown = set(names) - set(EDITS)
    if unknown:
        raise ValueError("Unknown harmless edit: " + ", ".join(sorted(unknown)))
    return names


def alarm(lineage_path):
    """The recovery script's own trigger, applied to a recorded lineage graph."""
    graph = CallGraph.from_json(json.loads(lineage_path.read_text(encoding="utf-8")))
    return bool(lineage_suspects(graph))


def passed(result):
    return {c["name"] for c in result["checks"] if c["status"] == "passed"}


def case(kind, edit, fired, before, after):
    new = sorted(passed(before) - passed(after))
    if kind == "fault":
        outcome = "correct_alarm" if fired else "missed"
    elif fired:
        outcome = "correct_alarm" if new else "false_positive"
    else:
        outcome = "missed" if new else "correct_silence"
    return dict(kind=kind, edit=edit, alarm=fired, tests_passed=len(passed(after)),
                tests_total=len(after["checks"]), new_failures=";".join(new), outcome=outcome)


def write_report(folder, state):
    """Collect every completed task's cases into false_positives.csv and .md."""
    rows = []
    for task_id, attempts in state["tasks"].items():
        if attempts:
            path = folder / attempts[-1]["folder"] / "alarms.json"
            if path.is_file():
                rows += [dict(task_id=task_id, **row) for row in json.loads(path.read_text(encoding="utf-8"))]
    if not rows:
        return
    with (folder / "false_positives.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    def percent(count, total):
        return "n/a" if not total else "%d/%d = %.1f%%" % (count, total, 100 * count / total)

    lines = ["# A.1 Detection reliability and false positives", "",
             "| Cases | Evaluated | Alarms | Correct alarms | False positives | Missed | False positive rate |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    groups = [("Clean (nothing changed)", [r for r in rows if r["kind"] == "clean"])]
    groups += [("Harmless: " + edit, [r for r in rows if r["kind"] == "harmless" and r["edit"] == edit])
               for edit in EDITS if any(r["edit"] == edit for r in rows)]
    clean_and_harmless = [r for r in rows if r["kind"] != "fault"]
    groups += [("Clean and harmless together", clean_and_harmless),
               ("Injected fault", [r for r in rows if r["kind"] == "fault"])]
    for label, group in groups:
        n = len(group)
        wrong = sum(r["outcome"] == "false_positive" for r in group)
        rate = "not applicable" if label == "Injected fault" else percent(wrong, n)
        lines.append("| %s | %d | %d | %d | %d | %d | %s |" % (
            label, n, sum(r["alarm"] for r in group), sum(r["outcome"] == "correct_alarm" for r in group),
            wrong, sum(r["outcome"] == "missed" for r in group), rate))
    faults = [r for r in rows if r["kind"] == "fault"]
    lines += ["",
              "False positive rate = cases incorrectly flagged / cases evaluated.",
              "",
              "Injected faults where the final program still passed everything the baseline passed: %s." % percent(
                  sum(not r["new_failures"] for r in faults), len(faults))]
    (folder / "false_positives.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
