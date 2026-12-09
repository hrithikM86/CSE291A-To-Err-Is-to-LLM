"""Offline tests: changed inputs, partial calls and grading cache provenance."""
import asyncio
import json
import shutil
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

import benchmark_micro as micro
import recover_pm_m5 as recovery
from experiment_checkpoints import grade_key, phase_once, pin_inputs


class ExperimentCheckpointTests(unittest.TestCase):
    def test_changed_inputs_refused_without_overwriting_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "identity.json"
            pin_inputs(path, {"temperature": 0, "model": "one"})
            pin_inputs(path, {"temperature": 0, "model": "one"}, existing=True)
            with self.assertRaises(ValueError):
                pin_inputs(path, {"temperature": 1, "model": "one"}, existing=True)
            self.assertEqual(json.loads(path.read_text())["temperature"], 0)

    def test_unfingerprinted_old_results_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "lack input fingerprints"):
                pin_inputs(Path(directory) / "identity.json", {}, existing=True)

    def test_partial_model_phase_is_not_repeated(self):
        with tempfile.TemporaryDirectory() as directory:
            model = AsyncMock(side_effect=RuntimeError("connection lost"))
            with self.assertRaisesRegex(RuntimeError, "connection lost"):
                asyncio.run(phase_once(directory, "trace.json", model))
            with self.assertRaisesRegex(RuntimeError, "Interrupted model phase"):
                asyncio.run(phase_once(directory, "trace.json", model))
            self.assertEqual(model.await_count, 1)

    def test_complete_phase_reused_and_code_tampering_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)

            async def generate():
                (folder / "final.py").write_text("def f(): return 1\n")
                return {"status": "completed"}

            model = AsyncMock(side_effect=generate)
            asyncio.run(phase_once(folder, "trace.json", model))
            result = asyncio.run(phase_once(folder, "trace.json", model))
            self.assertEqual(result["status"], "completed")
            self.assertEqual(model.await_count, 1)
            (folder / "final.py").write_text("def f(): return 2\n")
            with self.assertRaises(ValueError):
                asyncio.run(phase_once(folder, "trace.json", model))

    def test_grade_identity_includes_task_image_tests_and_evaluator(self):
        inputs = ["HumanEval/0", "def f(): return 1", "image", "dataset", "suite", {"grader": "one"}]
        first = grade_key(*inputs)
        for index in (0, 2, 3, 4, 5):
            changed = list(inputs)
            changed[index] = {"grader": "two"} if index == 5 else "changed"
            self.assertNotEqual(first, grade_key(*changed))

    def test_restore_uses_hash_verified_original_without_baseline_trace(self):
        source = recovery.ROOT / recovery.DEFAULT_SOURCE
        item = recovery.load_items()[14]
        archived = recovery.source_attempt(source, item["task_id"])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            study = root / "injection"
            task = study / "task-014" / "attempt-1"
            task.mkdir(parents=True)
            for name in ("trace.json", "lineage.json"):
                shutil.copy2(archived / name, task / name)
            (study / "study.json").write_text(json.dumps({
                "tasks": {item["task_id"]: [{"folder": "task-014/attempt-1"}]}
            }))
            out = root / "recovery"
            out.mkdir()
            args = SimpleNamespace(source=study, method="r1", context="drop",
                                   oracle_source="lineage", dry_run=True)
            with patch.object(recovery, "ROOT", root):
                trace = asyncio.run(recovery.recover_task(args, {}, item, out))
                self.assertTrue(trace["clean_copy_verified"])
                self.assertEqual(trace["clean_copy_source"], "faulty_run_original_output")
                self.assertEqual(trace["status"], "dry_run_stopped_at_model_call")
                data = json.loads((task / "trace.json").read_text())
                pm = next(s for s in data["stages"] if s["stage"] == "project_manager")
                pm["original_output"] += " unverified edit"
                (task / "trace.json").write_text(json.dumps(data))
                with self.assertRaisesRegex(RuntimeError, "does not match"):
                    asyncio.run(recovery.recover_task(args, {}, item, out))

    def test_grade_cache_invalidates_changed_tests_and_keeps_tasks_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            out = root / "out"
            out.mkdir()
            (root / "tests").mkdir()
            (root / "data").mkdir()
            for name in ("check_suites.py", "evaluate_humaneval.py", "recover_pm.py", "data/HumanEval.jsonl",
                         "tests/HumanEval_0.json", "tests/HumanEval_1.json"):
                (root / name).write_text(name)
            code = "def f(): return 1\n"
            raw = {"tasks": {f"HumanEval/{i}": {"index": i, "full": {"final_code": code},
                                                "r1": {"final_code": code}} for i in range(2)}}
            (out / "savings_raw.json").write_text(json.dumps(raw))
            passed = {"official_status": "passed", "additional_counts": {},
                      "checks": [{"status": "passed"}]}
            failed = {"official_status": "failed", "additional_counts": {},
                      "checks": [{"status": "failed"}]}
            args = SimpleNamespace(folder=out, image="tag")
            with patch.object(micro, "ROOT", root), \
                 patch.object(micro.rp, "load_items", return_value=[{"task_id": "HumanEval/0"}, {"task_id": "HumanEval/1"}]), \
                 patch.object(micro.subprocess, "run"), \
                 patch.object(micro.subprocess, "check_output", return_value="image"), \
                 patch("check_suites.load_suite", return_value={}), \
                 patch("check_suites.evaluate_artifact", side_effect=[passed, failed, passed]) as grader, \
                 patch.object(micro, "analyse_savings") as report:
                micro.grade(args)
                self.assertEqual(grader.call_count, 2)
                grades = report.call_args.args[2]
                self.assertTrue(grades[(0, micro.rp.h(code))])
                self.assertFalse(grades[(1, micro.rp.h(code))])
                micro.grade(args)
                self.assertEqual(grader.call_count, 2)
                (root / "tests/HumanEval_0.json").write_text("new test content")
                micro.grade(args)
                self.assertEqual(grader.call_count, 3)


if __name__ == "__main__":
    unittest.main()
