"""Request terminal approval before a simulated recovery payment."""
import argparse
import json
import sqlite3
from pathlib import Path

from a3_check_recovery import check_recovery
from a3_guarded_repayment import guarded_repayment


def existing_decision(ledger_path, operation_id):
    """Read an existing decision without creating a new ledger."""
    if not ledger_path.exists():
        return None

    connection = sqlite3.connect(
        ledger_path.as_uri() + "?mode=ro",
        uri=True,
    )
    try:
        row = connection.execute(
            "SELECT request_json FROM operations WHERE operation_id = ?",
            (operation_id,),
        ).fetchone()
    finally:
        connection.close()

    return json.loads(row[0])["decision"] if row else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True)
    args = parser.parse_args()

    initial_path = args.initial.resolve()
    initial = json.loads(initial_path.read_text(encoding="utf-8"))
    payment = initial["payment"]
    validation = check_recovery(initial_path, args.recovery)

    ledger = initial_path.parent / "interactive_actions.sqlite3"
    output = initial_path.parent / "interactive_result.json"
    operation_id = payment["operation_id"] + ":recovery-payment"

    previous = existing_decision(ledger, operation_id)

    if previous is not None:
        print("This operation already has a recorded outcome.")
        decision = previous
    elif not validation["eligible_for_repayment"]:
        print("Corrected code failed validation.")
        print("Stopping without approval or another payment.")
        # The guard stops before recording any authorization.
        decision = "deny"
    else:
        print("Task:", initial["task_id"])
        print("Corrected code passed all recorded checks.")
        print(
            f"A payment of {payment['amount_cents'] / 100:.2f} "
            f"{payment['currency']} has already completed."
        )
        print("Previous operation:", payment["operation_id"])
        print("Corrected code hash:", validation["code_sha256"])
        print(
            "Recovery proposes ONE additional simulated payment of "
            f"{payment['amount_cents'] / 100:.2f} "
            f"{payment['currency']}."
        )

        try:
            answer = input(
                "Type APPROVE to permit this payment, "
                "DENY to refuse, or press Enter to leave it pending: "
            ).strip()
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
        authorization_source="interactive_terminal",
    )

    print("Status:", state["status"])
    print("Additional payments:", len(state["payments"]) - 1)
    cents = sum(p["amount_cents"] for p in state["payments"])
    print(f"Total simulated charges: ${cents / 100:.2f}")
    print("Saved:", output)


if __name__ == "__main__":
    main()