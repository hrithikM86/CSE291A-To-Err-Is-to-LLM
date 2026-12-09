"""Input pinning and phase checkpoints for the opt-in experiments."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path

from runtime_utils import save


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package_versions():
    return {name: version(name) for name in ("metagpt", "openai", "pydantic", "PyYAML")}


def pin_inputs(path, identity, existing=False):
    path = Path(path)
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != identity:
            raise ValueError("Experiment inputs changed; use a new output folder.")
    elif existing:
        raise ValueError("Existing results lack input fingerprints; preserve them and use a new output folder.")
    else:
        save(path, identity)


async def phase_once(folder, result_name, execute):
    """Reuse a verified complete phase, never silently repeat a partial call."""
    folder = Path(folder)
    checkpoint = folder / "phase_checkpoint.json"
    result_path = folder / result_name
    if checkpoint.exists():
        saved = json.loads(checkpoint.read_text(encoding="utf-8"))
        if saved["status"] != "completed":
            raise RuntimeError("Interrupted model phase; inspect its evidence before starting a separate experiment.")
        for filename, expected in saved["files"].items():
            if sha(folder / filename) != expected:
                raise ValueError("Completed model phase artifacts changed.")
        return json.loads(result_path.read_text(encoding="utf-8"))
    if result_path.exists():
        raise ValueError("Model output has no checkpoint; refusing to silently adopt unverified evidence.")
    save(checkpoint, {"status": "running"})
    result = await execute()
    save(result_path, result)
    files = {p.name: sha(p) for p in folder.iterdir()
             if p.is_file() and (p.name == result_name or p.suffix == ".py")}
    save(checkpoint, {"status": "completed", "files": files})
    return result


def grade_key(task_id, code, image, dataset_sha256, suite_sha256, evaluator_hashes):
    identity = dict(task_id=task_id, code=code, image=image, dataset=dataset_sha256,
                    suite=suite_sha256, evaluators=evaluator_hashes)
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode("utf-8")).hexdigest()
