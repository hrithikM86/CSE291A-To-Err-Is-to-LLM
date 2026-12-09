import hashlib
import json
import os
from pathlib import Path
import tempfile

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("qwen", "deepseek")
MODES = ("drop", "stale", "retract", "both")
EDITS = ("trailing_newline", "crlf_line_endings", "strip_trailing_spaces", "collapse_blank_lines",
         "double_space_after_period", "bullet_marker_swap", "leading_courtesy_line", "synonym_headings")
ALIAS = "api-deepseek-4.1-flash"
ENDPOINT = "https://tritonai-api.ucsd.edu/v1"


class GenerationFailure(BaseException):
    pass


class InfrastructureFailure(BaseException):
    pass


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            json.dump(value, file, indent=2, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def extension_indices(count):
    if not 2 <= count <= 164:
        raise ValueError("extension-count must be 2..164")
    chosen = {0, 14}
    for index in range(count):
        # A deterministic spread, with both pilot tasks always represented.
        candidate = round(index * 163 / max(1, count - 1))
        if 0 <= candidate < 164:
            chosen.add(candidate)
        if len(chosen) == count:
            break
    for index in range(164):
        if len(chosen) == count:
            break
        chosen.add(index)
    return sorted(chosen)


def phases(index, plan):
    result = ["baseline", "injection", *MODES,
              *["harmless-" + edit for edit in EDITS],
              *["a3-" + mode for mode in MODES], "tracer"]
    if index in plan["extension_indices"]:
        result += ["memory-faulty", *["memory-" + mode for mode in MODES], "full-restart"]
        for role in ("coder", "test_engineer"):
            result += [f"determinism-{role}-{repeat}" for repeat in range(plan["repeats"])]
    return result


def dependencies(phase):
    if phase in ("baseline", "full-restart"):
        return []
    if phase == "injection" or phase.startswith("harmless-"):
        return ["baseline"]
    if phase in MODES or phase == "memory-faulty":
        return ["injection"]
    if phase.startswith("memory-"):
        return ["memory-faulty"]
    if phase.startswith("a3-"):
        return [phase[3:]]
    if phase == "tracer" or phase.startswith("determinism-"):
        return ["drop"]
    raise ValueError("Unknown phase: " + phase)


def roles(phase):
    if phase in ("baseline", "full-restart"):
        return ("product_manager", "architect", "project_manager", "coder", "test_engineer")
    if phase.startswith("a3-") or phase == "tracer":
        return ()
    if phase.startswith("determinism-"):
        return (phase[len("determinism-"):].rsplit("-", 1)[0],)
    return ("coder", "test_engineer")


def folder(run, model, index, phase):
    return Path(run) / model / f"task-{index:03d}" / phase


def artifact(run, model, index, phase):
    result = folder(run, model, index, phase) / f"task-{index:03d}"
    if phase in ("baseline", "injection", "full-restart") or phase.startswith("harmless-"):
        result /= "attempt-1"
    return result


def all_pass(value):
    if not value or not value.get("checks"):
        return None
    if any(c["status"] not in ("passed", "failed") for c in value["checks"]):
        return None
    return all(c["status"] == "passed" for c in value["checks"])


def files_snapshot(phase_folder):
    return {str(path.relative_to(phase_folder)): sha(path)
            for path in phase_folder.rglob("*") if path.is_file()
            and path.name not in ("phase.json", "console.log")
            and "memory" not in path.relative_to(phase_folder).parts
            and not path.name.endswith((".tmp", "-journal", "-wal", "-shm"))}


def verify(phase_folder, record):
    for name, expected in record.get("files", {}).items():
        if sha(Path(phase_folder) / name) != expected:
            raise InfrastructureFailure("Saved evidence changed: " + str(Path(phase_folder) / name))
