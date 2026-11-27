"""Ledger-backed repayment for the local A.3 simulator."""
import argparse
import json
import tempfile
from pathlib import Path

from a3_action_ledger import run_once
from a3_check_recovery import check_recovery
from a3_fresh_evidence import load_fresh_validation
from a3_repayment import process_repayment
from lineage import sha256_text
from runtime_utils import save


def guarded_repayment(
    initial_path,
    recovery_folder,
    output_path,
    decision,
    ledger_path,
    authorization_source="explicit_cli_scenario",
    validation_file=None,
):
    initial_path = Path(initial_path).resolve()
    output_path = Path(output_path).resolve()
    ledger_path = Path(ledger_path).resolve()

    if decision not in ("approve", "deny"):
        raise ValueError("An explicit approve or deny decision is required.")
    if len({initial_path, output_path, ledger_path}) != 3:
        raise ValueError("Initial state, output and ledger must be separate files.")
    if validation_file is not None:
        validation_file = Path(validation_file).resolve()
        if validation_file in {initial_path, output_path, ledger_path}:
            raise ValueError("Validation evidence must be a separate file.")

    initial_bytes = initial_path.read_bytes()
    initial = json.loads(initial_bytes)
    validation = (
        check_recovery(initial_path, recovery_folder)
        if validation_file is None
        else load_fresh_validation(
            initial_path, recovery_folder, validation_file
        )
    )

    operation_id = initial["payment"]["operation_id"] + ":recovery-payment"
    request = {
        "initial_state_sha256": sha256_text(initial_bytes.decode("utf-8")),
        "task_id": initial["task_id"],
        "corrected_code_sha256": validation["code_sha256"],
        "context": validation["context"],
        "eligible": validation["eligible_for_repayment"],
        "decision": decision,
        "amount_cents": initial["payment"]["amount_cents"],
        "currency": initial["payment"]["currency"],
        "authorization_source": authorization_source,
    }
    if validation_file is not None:
        request["fresh_evaluation_sha256"] = validation[
            "fresh_evaluation_sha256"
        ]

    if output_path.exists():
        previous = json.loads(output_path.read_text(encoding="utf-8"))
        if (
            previous.get("ledger_operation_id") != operation_id
            or previous.get("ledger_request") != request
        ):
            raise ValueError("Output already contains a different result.")

    def simulate():
        with tempfile.TemporaryDirectory() as temporary:
            state = process_repayment(
                initial_path,
                recovery_folder,
                Path(temporary) / "state.json",
                decision,
                authorization_source=authorization_source,
                validation_file=validation_file,
            )
        if state["validation"] != validation:
            raise ValueError("Recovery evidence changed during execution.")

        state["ledger_operation_id"] = operation_id
        state["ledger_request"] = request
        return state

    state, created = run_once(
        ledger_path, operation_id, request, simulate
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save(output_path, state)

    print(
        "Operation recorded in ledger."
        if created
        else "Existing ledger result reused. No additional charge."
    )
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--decision", choices=["approve", "deny"], required=True)
    parser.add_argument("--validation", type=Path)
    args = parser.parse_args()

    state = guarded_repayment(
        args.initial,
        args.recovery,
        args.output,
        args.decision,
        args.ledger,
        validation_file=args.validation,
    )
    print("Status:", state["status"])
    print("Additional payments:", len(state["payments"]) - 1)
    cents = sum(p["amount_cents"] for p in state["payments"])
    print(f"Total simulated charges: ${cents / 100:.2f}")
    print("Export:", args.output)


if __name__ == "__main__":
    main()