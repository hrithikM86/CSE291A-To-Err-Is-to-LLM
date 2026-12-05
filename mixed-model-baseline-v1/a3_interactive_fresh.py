"""Fresh Docker validation followed by interactive or simulated authorization."""
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from a3_fresh_evidence import load_fresh_validation
from a3_guarded_repayment import guarded_repayment
from a3_validate_fresh import validate_fresh


def previous_result(ledger, operation_id):
    if not ledger.exists():
        return None

    connection = sqlite3.connect(
        ledger.as_uri() + "?mode=ro", uri=True
    )
    try:
        row = connection.execute(
            "SELECT result_json FROM operations WHERE operation_id = ?",
            (operation_id,),
        ).fetchone()
    finally:
        connection.close()

    return json.loads(row[0]) if row else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True)
    parser.add_argument("--image", default="python:3.11-slim")
    parser.add_argument(
        "--decision",
        choices=["approve", "deny"],
        help=(
            "Simulate experiment authorization after validation. "
            "Omit this option for interactive approval."
        ),
    )
    args = parser.parse_args()

    initial_path = args.initial.resolve()
    initial = json.loads(initial_path.read_text(encoding="utf-8"))
    payment = initial["payment"]

    folder = initial_path.parent / "fresh-interactive"
    ledger = folder / "actions.sqlite3"
    output = folder / "result.json"
    operation_id = payment["operation_id"] + ":recovery-payment"
    previous = previous_result(ledger, operation_id)

    if previous is not None:
        print("Existing outcome found; no new approval or payment.")

        if (
            args.decision is not None
            and previous["validation"]["eligible_for_repayment"]
            and args.decision != previous["requested_decision"]
        ):
            parser.error(
                "This operation already has a different recorded decision. "
                "It cannot be overwritten. Use a separate output folder "
                "for an independent experiment scenario."
            )

        evidence_path = Path(
            previous["validation"]["fresh_evaluation_file"]
        )
        decision = previous["requested_decision"]

        # Preserve the original authorization source when resuming.
        authorization_source = previous["ledger_request"][
            "authorization_source"
        ]
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        evidence_path = (
            folder / "evaluations" / f"{stamp}-{uuid4().hex[:8]}.json"
        )

        print("Testing corrected code in Docker before requesting approval...")
        fresh = validate_fresh(
            initial_path, args.recovery, args.image, evidence_path
        )

        if fresh["status"] not in ("passed", "failed"):
            print("Evaluation unresolved. No approval or payment.")
            print("Evidence:", evidence_path)
            return

        validation = load_fresh_validation(
            initial_path, args.recovery, evidence_path
        )

        authorization_source = (
            "simulated_experiment_authorization"
            if args.decision is not None
            else "interactive_terminal"
        )

        if not validation["eligible_for_repayment"]:
            print("Corrected code failed checks. No approval requested.")
            # The guard records validation failure before creating a decision.
            decision = "deny"
        else:
            print("Task:", initial["task_id"])
            print("Fresh Docker validation: all checks passed.")
            print("Corrected code hash:", validation["code_sha256"])
            print("Evaluation hash:", validation["fresh_evaluation_sha256"])
            print(
                f"Previous completed payment: "
                f"{payment['amount_cents'] / 100:.2f} {payment['currency']}."
            )
            print(
                f"Proposed additional simulated payment: "
                f"{payment['amount_cents'] / 100:.2f} {payment['currency']}."
            )

            if args.decision is not None:
                decision = args.decision
                print(
                    "Simulated experiment authorization:",
                    decision.upper(),
                )
            else:
                try:
                    answer = input(
                        "APPROVE / DENY "
                        "(Enter leaves the operation pending): "
                    ).strip().upper()
                except (EOFError, KeyboardInterrupt):
                    print("\nNo decision received. No additional payment.")
                    return

                if answer not in ("APPROVE", "DENY"):
                    print("No explicit decision recorded. No additional payment.")
                    return

                decision = "approve" if answer == "APPROVE" else "deny"

    state = guarded_repayment(
        initial_path,
        args.recovery,
        output,
        decision,
        ledger,
        authorization_source=authorization_source,
        validation_file=evidence_path,
    )
    print("Validation:", state["validation"]["validation_source"])
    print("Status:", state["status"])
    print("Additional payments:", len(state["payments"]) - 1)
    print("Saved:", output)


if __name__ == "__main__":
    main()