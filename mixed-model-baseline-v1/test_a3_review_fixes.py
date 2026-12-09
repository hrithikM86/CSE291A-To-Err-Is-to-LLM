"""Regression tests for restored history tracking and fresh-evaluation retries."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from a3_check_recovery import check_recovery
from a3_fresh_evidence import load_fresh_validation
from a3_validate_fresh import validate_fresh
from lineage import instructions_text, model_settings_text, payload_routes, sha256_text
from role_lineage import RoleModelGraph
from run_a3_live import restore_saved_texts


class HistoryTrackingTests(unittest.TestCase):
    def setUp(self):
        graph = RoleModelGraph()
        self.spec = "Implement the requested function without using old answers."
        graph.add_source("specification", self.spec)
        outputs = {
            "project_manager": "The original verified project manager implementation plan.",
            "coder": "The old faulty coder implementation must be tracked in stale history.",
            "test_engineer": "The old reviewed implementation is another saved artifact.",
        }
        self.trace = {
            "specification": self.spec,
            "role_model_configs": {},
            "stages": [],
        }
        for role, text in outputs.items():
            config = {"model": "fixture", "temperature": 0}
            graph.add_source(
                f"model_config:{role}", model_settings_text(config),
                kind="configuration",
            )
            graph.add_source(
                f"instructions:{role}", instructions_text([role, "guidance"]),
                kind="configuration",
            )
            node = graph.start_call(role, [])
            graph.finish_call(node, output=text)
            self.trace["role_model_configs"][role] = config
            self.trace["stages"].append({
                "stage": role, "original_output": text,
                "role_prefix": role, "guidance": "guidance",
            })
        self.payment = {"operation_id": "fixture:initial", "status": "completed"}
        node = graph.start_call("competition_payment", [], kind="external_action")
        graph.finish_call(node, output=json.dumps(self.payment, sort_keys=True))
        self.graph = RoleModelGraph.from_json(graph.to_json())
        self.outputs = outputs

    def inputs(self, history):
        payload = {
            "original_specification": self.spec,
            "previous_stage": "project_manager",
            "previous_artifact": self.outputs["project_manager"],
            "earlier_attempt_history": history,
        }
        return self.graph.check_inputs(
            payload_routes(["specification", "project_manager"], payload),
            json.dumps(payload),
        )

    def test_stale_old_answer_creates_dependency_after_restore(self):
        history = [{"content": self.outputs["coder"]}]
        self.assertFalse(any(
            e["node"] == "coder#1" for e in self.inputs(history)
        ))
        restore_saved_texts(self.graph, self.trace, self.payment)
        edge = next(e for e in self.inputs(history) if e["node"] == "coder#1")
        self.assertEqual(edge["status"], "undeclared")
        self.graph.to_json()

    def test_removed_history_does_not_add_old_coder_dependency(self):
        restore_saved_texts(self.graph, self.trace, self.payment)
        self.assertFalse(any(e["node"] == "coder#1" for e in self.inputs([])))

    def test_changed_source_text_is_rejected_before_hydration(self):
        changed = copy.deepcopy(self.trace)
        changed["stages"][1]["original_output"] += " altered"
        with self.assertRaisesRegex(ValueError, "Saved source text differs"):
            restore_saved_texts(self.graph, changed, self.payment)
        self.assertEqual(self.graph._texts, {})


class FreshRetryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "source"
        self.recovery = self.root / "recovery"
        self.task = self.recovery / "task-000"
        self.task.mkdir(parents=True)
        self.source.mkdir()
        (self.root / "data").mkdir()
        (self.root / "tests").mkdir()
        self.initial = self.root / "payment.json"
        self.output = self.root / "fresh.json"
        self.image = "sha256:fixture"
        self.code = "def answer():\n    return 1\n"
        self.suite = {
            "task_id": "HumanEval/0", "cases": [{"name": "fixture"}],
        }
        self.write(self.initial, {
            "task_id": "HumanEval/0", "source_folder": "source",
        })
        self.write(self.source / "evaluation.json", {"image_id": self.image})
        self.write(self.source / "baseline_trace.json", {
            "stages": [{"stage": "project_manager", "delivered_output": "clean"}],
        })
        self.write(self.recovery / "study.json", {
            "method": "r1", "context": "drop", "dry_run": False,
            "tasks": {"HumanEval/0": {
                "folder": "task-000", "status": "completed", "evaluated": True,
            }},
        })
        self.write(self.task / "trace.json", {
            "task_id": "HumanEval/0", "status": "completed",
            "source_trace": "source/trace.json", "clean_copy_verified": True,
            "stages": [
                {"stage": "project_manager", "delivered_output": "clean"},
                {"stage": "test_engineer", "delivered_output": self.code},
            ],
        })
        (self.task / "final.py").write_text(self.code)
        (self.root / "data/HumanEval.jsonl").write_text("fixture dataset")
        self.write(self.root / "tests/HumanEval_0.json", self.suite)
        for name in ("check_suites.py", "evaluate_humaneval.py"):
            (self.root / name).write_text("# fixture evaluator\n")
        old = self.result("unresolved", "unresolved")
        old["code_sha256"] = sha256_text(self.code)
        self.write(self.task / "evaluation.json", {
            "task_id": "HumanEval/0", "image_id": self.image,
            "artifacts": {"recovered_final": old},
        })
        for module in ("a3_check_recovery", "a3_fresh_evidence", "a3_validate_fresh"):
            self.start_patch(f"{module}.ROOT", self.root)
            self.start_patch(f"{module}.load_suite", return_value=self.suite)
        self.start_patch(
            "a3_validate_fresh.load_items", return_value=[{"task_id": "HumanEval/0"}]
        )
        self.start_patch("a3_validate_fresh.subprocess.run")
        self.start_patch(
            "a3_validate_fresh.subprocess.check_output", return_value=self.image + "\n"
        )
        self.evaluate = self.start_patch(
            "a3_validate_fresh.evaluate_artifact",
            return_value=self.result("passed", "passed"),
        )

    def start_patch(self, *args, **kwargs):
        patcher = patch(*args, **kwargs)
        result = patcher.start()
        self.addCleanup(patcher.stop)
        return result

    @staticmethod
    def write(path, value):
        path.write_text(json.dumps(value))

    @staticmethod
    def result(additional, official):
        return {
            "checks": [
                {"kind": "additional", "name": "fixture", "status": additional},
                {"kind": "official", "name": "official_humaneval", "status": official},
            ],
            "additional_total": 1,
            "additional_counts": {
                s: int(additional == s)
                for s in ("passed", "failed", "timeout", "unresolved")
            },
            "official_status": official,
        }

    def test_unresolved_history_stays_ineligible_by_default(self):
        with self.assertRaisesRegex(ValueError, "unresolved"):
            check_recovery(self.initial, self.recovery)
        checked = check_recovery(
            self.initial, self.recovery, allow_unresolved=True
        )
        self.assertFalse(checked["eligible_for_repayment"])

    def test_fresh_retry_succeeds_without_rewriting_old_evaluation(self):
        previous = (self.task / "evaluation.json").read_bytes()
        result = validate_fresh(
            self.initial, self.recovery, self.image, self.output
        )
        self.evaluate.assert_called_once()
        self.assertEqual(result["status"], "passed")
        checked = load_fresh_validation(self.initial, self.recovery, self.output)
        self.assertTrue(checked["eligible_for_repayment"])
        self.assertEqual((self.task / "evaluation.json").read_bytes(), previous)

    def test_fresh_failed_code_remains_ineligible(self):
        self.evaluate.return_value = self.result("failed", "passed")
        result = validate_fresh(
            self.initial, self.recovery, self.image, self.output
        )
        self.assertEqual(result["status"], "failed")
        self.assertFalse(
            load_fresh_validation(self.initial, self.recovery, self.output)[
                "eligible_for_repayment"
            ]
        )

    def test_changed_code_cannot_bypass_integrity_checks(self):
        (self.task / "final.py").write_text("def answer():\n    return 2\n")
        with self.assertRaisesRegex(ValueError, "Code hash"):
            validate_fresh(self.initial, self.recovery, self.image, self.output)
        self.evaluate.assert_not_called()

    def test_wrong_historical_image_is_still_rejected(self):
        path = self.task / "evaluation.json"
        old = json.loads(path.read_text())
        old["image_id"] = "sha256:other"
        self.write(path, old)
        with self.assertRaisesRegex(ValueError, "Docker image"):
            validate_fresh(self.initial, self.recovery, self.image, self.output)
        self.evaluate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
