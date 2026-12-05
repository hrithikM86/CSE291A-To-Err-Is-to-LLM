"""Tests for persistent simulated-operation deduplication."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from a3_action_ledger import run_once


class ActionLedgerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.ledger = Path(temporary.name) / "actions.sqlite3"
        self.operation_id = "competition:HumanEval/14:repayment-1"
        self.request = {
            "task_id": "HumanEval/14",
            "amount_cents": 100,
            "currency": "USD",
            "decision": "approve",
        }

    def test_first_execution_is_recorded(self):
        execute = Mock(return_value={"status": "completed", "amount_cents": 100})

        result, created = run_once(
            self.ledger, self.operation_id, self.request, execute
        )

        self.assertTrue(created)
        self.assertEqual(result["amount_cents"], 100)
        execute.assert_called_once_with()

    def test_restart_reuses_result_without_execution(self):
        receipt = {"status": "completed", "amount_cents": 100}
        run_once(
            self.ledger, self.operation_id, self.request,
            lambda: receipt,
        )

        # A new connection reads the result left by the previous execution.
        execute = Mock(side_effect=AssertionError("Must not execute again"))
        result, created = run_once(
            self.ledger, self.operation_id, self.request, execute
        )

        self.assertFalse(created)
        self.assertEqual(result, receipt)
        execute.assert_not_called()

    def test_changed_parameters_are_rejected(self):
        run_once(
            self.ledger, self.operation_id, self.request,
            lambda: {"status": "completed"},
        )
        changed = dict(self.request, amount_cents=200)
        execute = Mock()

        with self.assertRaisesRegex(ValueError, "different parameters"):
            run_once(self.ledger, self.operation_id, changed, execute)

        execute.assert_not_called()

    def test_failed_simulation_is_not_recorded_as_completed(self):
        execute = Mock(side_effect=RuntimeError("Simulation failed"))

        with self.assertRaisesRegex(RuntimeError, "Simulation failed"):
            run_once(
                self.ledger, self.operation_id, self.request, execute
            )

        result, created = run_once(
            self.ledger, self.operation_id, self.request,
            lambda: {"status": "completed"},
        )
        self.assertTrue(created)
        self.assertEqual(result["status"], "completed")


if __name__ == "__main__":
    unittest.main()