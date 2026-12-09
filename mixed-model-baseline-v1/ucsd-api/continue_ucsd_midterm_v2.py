"""Continue the study while excluding trusted specification text from leak scans."""
import html
from pathlib import Path

import continue_ucsd_midterm as previous

runner = previous.runner
recovery = runner.p.recovery

ORIGINAL_FIND_POISON = recovery.find_poison
ORIGINAL_CONTINUATION_REPORT = previous.make_report

TRUSTED_SPECIFICATIONS = None


def find_poison(payload, poisoned, recovered_texts):
    """Scan recovery-delivered content without counting the trusted task spec."""
    specification = recovery.norm(payload.get("original_specification"))

    if (
        TRUSTED_SPECIFICATIONS is None
        or specification not in TRUSTED_SPECIFICATIONS
    ):
        raise runner.StopRun(
            "Recovery payload does not contain a verified dataset specification."
        )

    # Only the diagnostic scan changes. The original payload is not modified,
    # and the model still receives the complete original specification.
    inspected = {
        key: value
        for key, value in payload.items()
        if key != "original_specification"
    }

    # Previous artifact, reconstructed history, notices and other fields
    # remain subject to the original check.
    return ORIGINAL_FIND_POISON(
        inspected, poisoned, recovered_texts
    )


def install_policy(root):
    path = root / "trusted_specification_scan_policy.json"
    policy = {
        "schema_version": "trusted-specification-leak-scan/v1",
        "controller_file": Path(__file__).name,
        "controller_sha256": runner.p.baseline.sha(
            Path(__file__).resolve()
        ),
        "previous_controller_sha256": runner.p.baseline.sha(
            Path(previous.__file__).resolve()
        ),
        "excluded_scan_field": "original_specification",
        "specification_verified_against": "data/HumanEval.jsonl",
        "dataset_sha256": runner.p.baseline.sha(
            runner.ROOT / "data/HumanEval.jsonl"
        ),
        "model_payload_modified": False,
        "generation_settings_modified": False,
        "other_payload_fields_still_scanned": True,
    }

    if path.exists():
        if runner.read(path) != policy:
            raise runner.StopRun(
                "The trusted-specification scan policy changed. "
                "Restore the saved controller before resuming."
            )
    else:
        runner.save(path, policy)


def make_report(root, state, journal):
    ORIGINAL_CONTINUATION_REPORT(root, state, journal)

    policy_path = root / "trusted_specification_scan_policy.json"
    if not policy_path.exists():
        return

    policy = runner.read(policy_path)
    report_path = root / "report.json"
    report = runner.read(report_path)
    report["trusted_specification_scan_policy"] = policy
    runner.save(report_path, report)

    note = (
        "<h2>Trusted-specification scan correction</h2>"
        "<p>The recovery leak diagnostic excludes the original specification "
        "after verifying it against the dataset. Code supplied in the task "
        "specification can overlap with generated code and must not alone "
        "be classified as retained faulty history. The previous artifact "
        "and reconstructed history remain scanned. Model inputs, tests and "
        "generation settings are unchanged.</p>"
        "<p>Policy record: <code>"
        + html.escape(policy_path.name)
        + "</code>.</p>"
    )

    page_path = root / "report.html"
    page = page_path.read_text(encoding="utf-8")
    page = page.replace("</body>", note + "</body>")
    page_path.write_text(page, encoding="utf-8")


def execute(args, root):
    global TRUSTED_SPECIFICATIONS

    install_policy(root)
    TRUSTED_SPECIFICATIONS = {
        recovery.norm(item["prompt"])
        for item in runner.p.load_items()
    }

    recovery.find_poison = find_poison
    try:
        previous.execute(args, root)
    finally:
        recovery.find_poison = ORIGINAL_FIND_POISON


if __name__ == "__main__":
    runner.Requests = previous.Requests
    runner.make_report = make_report
    runner.execute = execute
    runner.main()