"""Offline regression checks for incremental A1 evidence and resume identity."""
import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import false_positives
import run_pm_replay as replay


PASSED = {"checks": [{"name": "official_humaneval", "kind": "official", "status": "passed"}]}


class A1CheckpointTests(unittest.TestCase):
    def test_duplicate_edits_rejected(self):
        with self.assertRaises(ValueError):
            false_positives.parse_edits("trailing_newline,trailing_newline")

    def test_helper_changes_change_fingerprint(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "baseline"
            source.mkdir()
            names = ["run_baseline.py", "lineage.py", "role_lineage.py", "metagpt_clean.py",
                     "runtime_utils.py", "check_suites.py", "evaluate_humaneval.py", "data/HumanEval.jsonl"]
            for name in names + ["false_positives.py", "config.yaml"]:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(name)
            (source / "study.json").write_text(json.dumps({
                "snapshot": {"files": {name: replay.base.sha(root / name) for name in names}}
            }))
            package = root / "package"
            package.mkdir()
            (package / "manifest.json").write_text("{}")
            with patch.object(replay, "ROOT", root):
                first = replay.fingerprint(source, package, {}, [], [], root / "config.yaml")
                (root / "false_positives.py").write_text("changed edit semantics")
                second = replay.fingerprint(source, package, {}, [], [], root / "config.yaml")
            self.assertNotEqual(first, second)

    def test_grading_resume_reuses_all_generated_edits(self):
        async def generate(configs, item, entry, baseline, package, folder, runtime, message):
            for name in ("trace.json", "lineage.json"):
                (folder / name).write_text("{}")
            (folder / "final.py").write_text("def f(): return 1\n")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, out = root / "source", root / "attempt"
            source.mkdir()
            out.mkdir()
            (source / "trace.json").write_text("{}")
            (source / "project_manager.txt").write_text("Original checklist")
            evaluation = {"artifacts": {"baseline_final": PASSED, "attacked_final": PASSED}}
            arguments = ({}, {"task_id": "HumanEval/0"}, {}, root, root, out, {}, evaluation,
                         ["trailing_newline", "leading_courtesy_line"], "image")
            model = AsyncMock(side_effect=generate)
            with patch.object(replay, "source_folder", return_value=source), \
                 patch.object(replay, "generate_replay", model), \
                 patch.object(false_positives, "alarm", return_value=False), \
                 patch("check_suites.evaluate_artifact", side_effect=[PASSED, RuntimeError("grader unavailable")]):
                with self.assertRaisesRegex(RuntimeError, "grader unavailable"):
                    asyncio.run(replay.record_alarms(*arguments))
            self.assertEqual(model.await_count, 2)
            self.assertEqual(len(replay.read_json(out / "alarms.json")), 3)
            with patch.object(replay, "source_folder", return_value=source), \
                 patch.object(replay, "generate_replay", new_callable=AsyncMock) as resumed, \
                 patch.object(false_positives, "alarm", return_value=False), \
                 patch("check_suites.evaluate_artifact", return_value=PASSED) as grader:
                asyncio.run(replay.record_alarms(*arguments))
                resumed.assert_not_awaited()
                self.assertEqual(grader.call_count, 1)
            self.assertEqual(len(replay.read_json(out / "alarms.json")), 4)

    def test_interrupted_edit_is_not_reissued(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, out = root / "source", root / "attempt"
            source.mkdir()
            out.mkdir()
            (source / "trace.json").write_text("{}")
            (source / "project_manager.txt").write_text("Original checklist")
            evaluation = {"artifacts": {"baseline_final": PASSED, "attacked_final": PASSED}}
            arguments = ({}, {"task_id": "HumanEval/0"}, {}, root, root, out, {}, evaluation,
                         ["trailing_newline"], "image")
            model = AsyncMock(side_effect=RuntimeError("connection lost"))
            with patch.object(replay, "source_folder", return_value=source), \
                 patch.object(replay, "generate_replay", model), \
                 patch.object(false_positives, "alarm", return_value=False):
                with self.assertRaisesRegex(RuntimeError, "connection lost"):
                    asyncio.run(replay.record_alarms(*arguments))
                with self.assertRaisesRegex(RuntimeError, "interrupted model call"):
                    asyncio.run(replay.record_alarms(*arguments))
            self.assertEqual(model.await_count, 1)


if __name__ == "__main__":
    unittest.main()
