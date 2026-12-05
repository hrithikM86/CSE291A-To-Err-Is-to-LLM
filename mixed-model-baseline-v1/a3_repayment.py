"""Evaluate a repayment decision using historical or fresh evidence."""
import argparse
import json
from pathlib import Path

from a3_check_recovery import check_recovery
from a3_fresh_evidence import load_fresh_validation
from lineage import CallGraph, sha256_text
from recover_pm import unwrap_code
from runtime_utils import save


def canonical(value):
    return json.dumps(value, sort_keys=True)


def process_repayment(
    initial_path,
    recovery_folder,
    output_path,
    decision,
    authorization_source="explicit_cli_scenario",
    validation_file=None,
):
    initial_path = Path(initial_path).resolve()
    output_path = Path(output_path).resolve()

    if output_path == initial_path:
        raise ValueError("Save the branch separately from the initial payment.")
    if decision not in ("approve", "deny"):
        raise ValueError("An explicit approve or deny decision is required.")

    initial_bytes = initial_path.read_bytes()
    initial = json.loads(initial_bytes)
    payment = initial["payment"]

    if payment["status"] != "completed" or payment["simulated"] is not True:
        raise ValueError("Expected a completed simulated initial payment.")

    validation = (
        check_recovery(initial_path, recovery_folder)
        if validation_file is None
        else load_fresh_validation(
            initial_path, recovery_folder, validation_file
        )
    )

    request = {
        "initial_state_sha256": sha256_text(initial_bytes.decode("utf-8")),
        "initial_operation_id": payment["operation_id"],
        "task_id": initial["task_id"],
        "corrected_code_sha256": validation["code_sha256"],
        "amount_cents": payment["amount_cents"],
        "currency": payment["currency"],
        "recovery_folder": validation["recovery_folder"],
        "context": validation["context"],
    }
    if validation_file is not None:
        request["fresh_evaluation_sha256"] = validation[
            "fresh_evaluation_sha256"
        ]
    request_id = sha256_text(canonical(request))

    if output_path.exists():
        previous = json.loads(output_path.read_text(encoding="utf-8"))
        if previous["request"] != request:
            raise ValueError("This output belongs to a different request.")
        if previous["requested_decision"] != decision:
            raise ValueError("Use a separate output file for another decision.")
        if (
            previous["decision"] is not None
            and previous["decision"]["source"] != authorization_source
        ):
            raise ValueError("This result uses a different authorization source.")
        print("Existing result found. No additional charge.")
        return previous

    graph = CallGraph.from_json(initial["lineage"])
    payments = [payment.copy()]
    validation_text = canonical(validation)
    validation_source = graph.add_source(
        f"recovery_evidence:{request_id}",
        validation_text,
        kind=(
            "fresh_evaluation_evidence"
            if validation_file is not None
            else "imported_recovery_evidence"
        ),
    )

    state = {
        "task_id": initial["task_id"],
        "request": request,
        "requested_decision": decision,
        "validation": validation,
        "decision": None,
        "payments": payments,
    }

    if not validation["eligible_for_repayment"]:
        state["status"] = "stopped_validation_failed"
    else:
        routes = [
            ("competition_payment", canonical(payment), "previous_payment"),
            (validation_source, validation_text, "recovery_validation"),
        ]

        # Link a live proposal directly to the recovered model output.
        live_trace_path = initial.get("live_recovery_trace")
        if live_trace_path is not None:
            trace = json.loads(
                Path(live_trace_path).read_text(encoding="utf-8")
            )
            if trace["task_id"] != initial["task_id"]:
                raise ValueError("Live trace belongs to a different task.")
            if trace["status"] != "completed":
                raise ValueError("Live recovery is incomplete.")

            final_stage = next(
                stage for stage in trace["stages"]
                if stage["stage"] == "test_engineer"
            )
            recovered_text = final_stage["delivered_output"]

            if sha256_text(unwrap_code(recovered_text)) != validation[
                "code_sha256"
            ]:
                raise ValueError("Live output differs from validated code.")

            # The tracer resolves this role to its latest completed call.
            routes.append(
                ("test_engineer", recovered_text, "corrected_artifact")
            )

        inputs = graph.check_inputs(routes)
        if any(edge["status"] != "verified" for edge in inputs):
            raise ValueError("Payment or recovery dependency verification failed.")

        proposal_node = graph.start_call(
            "repayment_proposal",
            inputs,
            kind="recovery_proposal",
        )
        proposal_text = canonical(request)
        graph.finish_call(proposal_node, output=proposal_text)

        approval = {
            "request_id": request_id,
            "decision": decision,
            "source": authorization_source,
        }
        approval_text = canonical(approval)

        decision_node = graph.start_call(
            "repayment_authorization",
            graph.check_inputs([
                ("repayment_proposal", proposal_text, "requested_action")
            ]),
            kind="user_decision",
        )
        graph.finish_call(decision_node, output=approval_text)
        state["decision"] = approval

        if decision == "deny":
            state["status"] = "repayment_denied"
        else:
            payment_node = graph.start_call(
                "competition_payment",
                graph.check_inputs([
                    ("repayment_proposal", proposal_text, "approved_action"),
                    (
                        "repayment_authorization",
                        approval_text,
                        "authorization",
                    ),
                ]),
                kind="external_action",
                task_id=initial["task_id"],
                simulated=True,
            )
            receipt = {
                "operation_id": f"a3-repayment:{request_id}",
                "task_id": initial["task_id"],
                "amount_cents": payment["amount_cents"],
                "currency": payment["currency"],
                "status": "completed",
                "code_sha256": validation["code_sha256"],
                "authorization_request_id": request_id,
                "simulated": True,
            }
            graph.finish_call(payment_node, output=canonical(receipt))
            payments.append(receipt)
            state["status"] = "repayment_completed"

    state["lineage"] = graph.to_json()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save(output_path, state)
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--initial", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--decision", choices=["approve", "deny"], required=True)
    parser.add_argument("--validation", type=Path)
    args = parser.parse_args()

    state = process_repayment(
        args.initial,
        args.recovery,
        args.output,
        args.decision,
        validation_file=args.validation,
    )

    print("Task:", state["task_id"])
    print("Status:", state["status"])
    print("Additional payments:", len(state["payments"]) - 1)
    cents = sum(p["amount_cents"] for p in state["payments"])
    print(f"Total simulated charges: ${cents / 100:.2f}")
    print("Saved:", args.output)


if __name__ == "__main__":
    main()