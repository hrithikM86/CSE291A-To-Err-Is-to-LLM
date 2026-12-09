"""Regression tests for the simulated payment guard."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from a3_payment import record_initial_payment
from a3_repayment import process_repayment
from lineage import CallGraph, sha256_text


class RepaymentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.initial = self.root / "initial.json"
        self.output = self.root / "branch/state.json"
        self.recovery = self.root / "saved-recovery"

        # Use the real tracer and initial-payment function.
        graph = CallGraph()
        graph.add_source("specification", "Implement the function.")
        node = graph.start_call(
            "test_engineer",
            graph.check_inputs([
                ("specification", "Implement the function.", "specification")
            ]),
        )
        original_code = "def answer():\n    return 0\n"
        graph.finish_call(node, output=original_code)

        record_initial_payment(
            state_path=self.initial,
            graph=graph,
            producer="test_engineer",
            artifact_text=original_code,
            task_id="HumanEval/14",
            code_hash=sha256_text(original_code),
            source_folder="fixture/source",
        )
        self.initial_bytes = self.initial.read_bytes()

        # Only historical recovery validation is simulated in these unit tests.
        self.validation = {
            "task_id": "HumanEval/14",
            "context": "drop",
            "recovery_folder": str(self.recovery),
            "code_sha256": sha256_text("def answer():\n    return 1\n"),
            "official_status": "passed",
            "additional_passed": 3,
            "additional_total": 3,
            "eligible_for_repayment": True,
            "validation_source": "test_fixture",
        }
        validator = patch(
            "a3_repayment.check_recovery",
            return_value=self.validation,
        )
        self.validator = validator.start()
        self.addCleanup(validator.stop)

    def run_case(self, decision):
        return process_repayment(
            self.initial, self.recovery, self.output, decision
        )

    def payment_nodes(self, state):
        graph = CallGraph.from_json(state["lineage"])
        return [
            node for node in graph.nodes.values()
            if node["kind"] == "external_action"
            and node.get("role") == "competition_payment"
        ]

    def test_denial_blocks_repayment_and_survives_restart(self):
        state = self.run_case("deny")
        self.assertEqual(state["status"], "repayment_denied")
        self.assertEqual(len(state["payments"]), 1)
        self.assertEqual(len(self.payment_nodes(state)), 1)

        saved = self.output.read_bytes()
        self.assertEqual(self.run_case("deny"), state)
        self.assertEqual(self.output.read_bytes(), saved)

    def test_approval_pays_once_and_survives_restart(self):
        state = self.run_case("approve")
        self.assertEqual(state["status"], "repayment_completed")
        self.assertEqual(len(state["payments"]), 2)
        self.assertEqual(len(self.payment_nodes(state)), 2)
        self.assertEqual(
            sum(p["amount_cents"] for p in state["payments"]), 200
        )
        self.assertEqual(
            len({p["operation_id"] for p in state["payments"]}), 2
        )

        graph = CallGraph.from_json(state["lineage"])
        payment = self.payment_nodes(state)[-1]
        approval_edges = [
            edge for edge in payment["inputs"]
            if edge["via"] == "authorization"
        ]
        self.assertEqual(len(approval_edges), 1)
        self.assertEqual(approval_edges[0]["status"], "verified")
        approval_node = graph.nodes[approval_edges[0]["node"]]
        self.assertEqual(approval_node["kind"], "user_decision")
        self.assertEqual(
            approval_node["output_sha256"],
            sha256_text(json.dumps(state["decision"], sort_keys=True)),
        )
        self.assertEqual(state["decision"]["decision"], "approve")
        self.assertEqual(
            state["payments"][-1]["authorization_request_id"],
            state["decision"]["request_id"],
        )

        saved = self.output.read_bytes()
        self.assertEqual(self.run_case("approve"), state)
        self.assertEqual(self.output.read_bytes(), saved)
        self.assertEqual(self.initial.read_bytes(), self.initial_bytes)

    def test_failed_validation_stops_before_authorization(self):
        self.validation.update(
            eligible_for_repayment=False,
            additional_passed=2,
        )
        state = self.run_case("approve")

        self.assertEqual(state["status"], "stopped_validation_failed")
        self.assertIsNone(state["decision"])
        self.assertEqual(len(state["payments"]), 1)
        graph = CallGraph.from_json(state["lineage"])
        self.assertFalse(any(
            node.get("role") == "repayment_authorization"
            for node in graph.nodes.values()
        ))

    def test_invalid_evidence_creates_no_branch_or_payment(self):
        self.validator.side_effect = ValueError("Code hash mismatch")

        with self.assertRaisesRegex(ValueError, "Code hash mismatch"):
            self.run_case("approve")

        self.assertFalse(self.output.exists())
        self.assertEqual(self.initial.read_bytes(), self.initial_bytes)

    def test_existing_decision_cannot_be_overwritten(self):
        self.run_case("deny")
        saved = self.output.read_bytes()

        with self.assertRaisesRegex(ValueError, "separate output file"):
            self.run_case("approve")

        self.assertEqual(self.output.read_bytes(), saved)

    def test_approval_cannot_be_reused_for_changed_code(self):
        self.run_case("approve")
        saved = self.output.read_bytes()
        self.validation["code_sha256"] = sha256_text("different code")

        with self.assertRaisesRegex(ValueError, "different request"):
            self.run_case("approve")

        self.assertEqual(self.output.read_bytes(), saved)


if __name__ == "__main__":
    unittest.main()