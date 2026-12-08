"""One 81920-token probe using the existing verified single-request helper."""
from pathlib import Path

import retry_ucsd_16384_once as probe


def main():
    probe.NEW_LIMIT = 81920
    probe.OUTPUT = (
        probe.ROOT
        / "runs/ucsd-deepseek-81920-once"
        / "task-032-baseline-test_engineer.json"
    )

    print("Task: HumanEval/32 — baseline Test Engineer")
    print("One API request; automatic retries disabled.")
    print("Output-token limit: 81,920")
    print(
        "Estimated output charge if fully consumed: "
        "$0.06144, plus input tokens."
    )

    probe.main()


if __name__ == "__main__":
    main()