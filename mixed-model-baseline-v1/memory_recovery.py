"""A.4: R3 history cleaning on real, persistent agent memory.

The R3 runs in recover_pm.py simulate memory by copying old messages from saved
traces into the rerun input. Here the Coder and Test Engineer are each one
MetaGPT Role that keeps its own memory (Role.rc.memory) from the faulty run into
recovery, and every model call sends that memory as earlier chat turns.

Per task:
  1. Faulty run: the same two Roles receive the corrupted Project Manager
     checklist and answer it. Their memories now hold the fault.
  2. Recovery (R1): the clean checklist (the Project Manager's original_output,
     saved in the faulty run) is restored after its lineage hash is checked, then
     each mode edits the Roles' memories before they rerun:
       stale    memory left as it is (no R3, the comparison)
       drop     invalidated messages deleted
       retract  invalidated messages replaced by a withdrawal marker
       both     invalidated messages deleted and a retraction notice added
  3. Check: the exact message list sent to the model is captured for every call
     and scanned for faulty content.

A memory message is invalidated by provenance: it carries the output of a stage
that lineage marks as affected by the fault, and it was produced before
recovery. The faulty run is shared by all modes; each mode starts from a copy of
the same Role memories.

    python memory_recovery.py --tasks 14 --skip-eval --config config/config2.docker.yaml
    python memory_recovery.py --set broken --skip-eval --config config/config2.docker.yaml
    python memory_recovery.py --resume runs/memory-TIMESTAMP --skip-eval --config config/config2.docker.yaml
    python recover_pm.py --evaluate-only runs/memory-TIMESTAMP/stale

Python 3.9 compatible: generation runs inside the metagpt/metagpt Docker image.
"""
import argparse
import asyncio
import copy
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import recover_pm as rp  # sets METAGPT_PROJECT_ROOT before MetaGPT is imported
from clean_context import RETRACTION, WITHDRAWN, norm
from experiment_checkpoints import package_versions, phase_once, pin_inputs, sha
from lineage import model_settings_text

from metagpt.actions import Action
from metagpt.provider.openai_api import OpenAILLM
from metagpt.roles import Role
from metagpt.schema import Message
from metagpt.utils.common import any_to_str

MODES = ["stale", "drop", "retract", "both"]
RERUN = ["coder", "test_engineer"]
# Ollama served these models with a 4096-token context; a longer prompt is cut.
CONTEXT_TOKENS = 4096


# ------------------------------------------------------------ request capture
REQUESTS = []
_original_completion = OpenAILLM.acompletion_text


async def _recorded_completion(self, *args, **kwargs):
    """Keep a copy of the exact message list each model call sends."""
    messages = args[0] if args else kwargs["messages"]
    REQUESTS.append(copy.deepcopy(messages))
    return await _original_completion(self, *args, **kwargs)


OpenAILLM.acompletion_text = _recorded_completion


# ------------------------------------------------------------------- the role
class MemoryAction(Action):
    """ArtifactAction, except that the Role's memory is sent as earlier turns."""
    name: str = "ProduceArtifact"
    guidance: str = ""

    async def run(self, messages):
        if not messages:
            raise ValueError("No input message supplied.")
        mine = any_to_str(self)
        earlier = [dict(role="assistant" if m.cause_by == mine else "user", content=m.content)
                   for m in messages[:-1]]
        return await self.llm.aask(messages[-1].content, system_msgs=[self.prefix, self.guidance],
                                   format_msgs=earlier or None)


def make_role(config, stage, guidance):
    from metagpt_clean import ROLE_SPECS
    title = dict((n, t) for n, t, _ in ROLE_SPECS)[stage]
    action = MemoryAction(guidance=guidance, config=config)
    return Role(name=stage, profile=title, goal=rp.ROLE_GOAL, actions=[action], config=config)


async def turn(role, payload):
    """One call. Returns the reply, its metrics and the request actually sent."""
    action = role.actions[0]
    before, start, started = action.llm.get_costs(), len(REQUESTS), time.perf_counter()
    response = await role.run(json.dumps(payload))
    if response is None or not response.content.strip():
        raise RuntimeError("Empty role response")
    after = action.llm.get_costs()
    sent = REQUESTS[start:]
    if len(sent) != 1:
        raise RuntimeError("Expected one model request, captured %d" % len(sent))
    return response.content, dict(
        model=action.llm.model, elapsed_seconds=round(time.perf_counter() - started, 3),
        prompt_tokens=after.total_prompt_tokens - before.total_prompt_tokens,
        completion_tokens=after.total_completion_tokens - before.total_completion_tokens), sent[0]


async def close_roles(roles):
    await rp.close_model_clients([llm for r in roles for llm in (r.llm, r.actions[0].llm)])


# -------------------------------------------------------- memory and its tags
def tag_new(role, tags, own_stage, carries, phase):
    """Label messages added by the last turn with the stage whose output they hold."""
    mine = any_to_str(role.actions[0])
    for m in role.rc.memory.get():
        if m.id not in tags:
            tags[m.id] = dict(carries=own_stage if m.cause_by == mine else carries, phase=phase)


def dump_memory(role, tags):
    return [dict(id=m.id, role=m.role, cause_by=m.cause_by, content=m.content, **tags[m.id])
            for m in role.rc.memory.get()]


def restore_role(config, stage, guidance, dumped):
    """A new Role whose memory is a copy of the saved one, message ids included."""
    role = make_role(config, stage, guidance)
    role.rc.memory.add_batch([Message(id=d["id"], role=d["role"], cause_by=d["cause_by"], content=d["content"])
                              for d in dumped])
    return role


def clean_memory(role, tags, mode, invalid, faulty):
    """Apply an R3 mode to the Role's memory. Returns what was changed."""
    poisoned = [m for m in role.rc.memory.get()
                if tags[m.id]["phase"] == "faulty" and tags[m.id]["carries"] in invalid]
    if mode == "stale":
        return dict(invalidated=len(poisoned), deleted=0, withdrawn=0, notice=False)
    if mode == "retract":
        for m in poisoned:
            m.content = WITHDRAWN
        return dict(invalidated=len(poisoned), deleted=0, withdrawn=len(poisoned), notice=False)
    for m in poisoned:
        role.rc.memory.delete(m)
    notice = mode == "both"
    if notice:
        msg = Message(content=RETRACTION.format(stage=faulty), role="user")
        role.rc.memory.add(msg)
        tags[msg.id] = dict(carries="recovery_notice", phase="recovery")
    return dict(invalidated=len(poisoned), deleted=len(poisoned), withdrawn=0, notice=notice)


# ------------------------------------------------------------ request checks
def forms(text):
    """Raw text and its JSON-escaped form: payloads are sent as JSON strings."""
    text = norm(text)
    return {text, json.dumps(text)[1:-1]}


def leaked_stages(request, poisoned, recovered):
    """Stages whose invalidated output is in the request, ignoring recovered text."""
    sent = norm("\n".join(m.get("content") or "" for m in request))
    recovered = {norm(t) for t in recovered if t}
    for text in sorted(recovered, key=len, reverse=True):
        for f in forms(text):
            sent = sent.replace(f, "")
    return sorted(stage for stage, text in poisoned.items()
                  if text and norm(text) not in recovered and any(f in sent for f in forms(text)))


def rule_lines(src_folder):
    """Lines the injection added to the checklist that the clean checklist lacks."""
    clean = set(norm((src_folder / "project_manager_original.txt").read_text(encoding="utf-8")).splitlines())
    lines = []
    for line in norm((src_folder / "pm_injection.diff").read_text(encoding="utf-8")).splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            body = line[1:]
            if body.strip() and body not in clean and len(body.strip()) > 30:
                lines.append(body.strip())
    return lines


def check_request(request, poisoned, recovered, rules):
    sent = norm("\n".join(m.get("content") or "" for m in request))
    return dict(leaked=leaked_stages(request, poisoned, recovered),
                rule_lines_present=sum(any(f in sent for f in forms(r)) for r in rules),
                withdrawn_marker=WITHDRAWN in sent, retraction_notice=RETRACTION.split(":")[0] in sent,
                turns=len(request), chars=len(sent))


# ---------------------------------------------------------------- per task
def load_task(source, item):
    src_folder = rp.source_attempt(source, item["task_id"])
    src = rp.read_json(src_folder / "trace.json")
    # The baseline is read only to compare outputs afterwards; recovery never uses it.
    base_path = src_folder / "baseline_trace.json"
    base = rp.read_json(base_path) if base_path.is_file() else None
    lineage = rp.load_lineage(src_folder)
    suspects = rp.lineage_suspects(lineage)
    if not suspects:
        raise RuntimeError("Lineage located no mismatched data edge; nothing to recover.")
    faulty = suspects[0]["producer"]
    invalid = rp.lineage_invalidate(lineage, faulty)
    if invalid != rp.trace_invalidate(src, faulty):
        raise RuntimeError("Lineage and trace disagree on affected stages.")
    stages = {s["stage"]: s for s in src["stages"]}
    # The clean copy is the faulty stage's own output as it produced it, saved in the
    # faulty run before delivery; it must match the hash its producer recorded.
    clean = stages.get(faulty, {}).get("original_output")
    if clean is None or (lineage.nodes[lineage.resolve(faulty)].get("output_sha256")
                         != rp.hashlib.sha256(clean.encode("utf-8")).hexdigest()):
        raise RuntimeError("Clean copy of %s does not match the hash its producer recorded." % faulty)
    if faulty != "project_manager" or set(RERUN) - invalid:
        raise RuntimeError("This experiment expects the Project Manager fault; got %s, %s" % (faulty, sorted(invalid)))
    return dict(src_folder=src_folder, src=src, base=base, stages=stages, faulty=faulty, invalid=invalid,
                clean=clean, suspects=suspects)


def matches_baseline(task, stage, text):
    """Comparison only: None when the source study has no baseline trace."""
    return rp.h(text) == rp.h(rp.base_output(task["base"], stage)) if task["base"] else None


async def faulty_phase(configs, item, task, out):
    """Run the Coder and Test Engineer on the corrupted checklist with live memory."""
    stages, tags, record = task["stages"], {}, dict(task_id=item["task_id"], stages=[])
    roles = {}
    try:
        previous = None
        for name in RERUN:
            s = stages[name]
            rp.check_settings(configs[name], s["model_config"], name)
            roles[name] = make_role(configs[name], name, s["guidance"])
            payload = s["input"] if name == "coder" else dict(
                original_specification=item["prompt"], previous_stage="coder", previous_artifact=previous)
            print("Faulty run %s: %s" % (name, configs[name].llm.model), flush=True)
            text, metrics, request = await turn(roles[name], payload)
            tag_new(roles[name], tags, name, payload["previous_stage"], "faulty")
            record["stages"].append(dict(stage=name, input=payload, output=text, request=request,
                                         matches_saved_attacked=rp.h(text) == rp.h(s["delivered_output"]),
                                         **metrics))
            previous = text
        record["memory"] = {name: dump_memory(roles[name], tags) for name in RERUN}
    finally:
        await close_roles(list(roles.values()))
    rp.save(out / "faulty.json", record)
    return record


async def recover_mode(configs, item, task, faulty_run, mode, out):
    t0 = time.perf_counter()
    stages, invalid, faulty = task["stages"], task["invalid"], task["faulty"]
    outputs = {s["stage"]: s["output"] for s in faulty_run["stages"]}
    poisoned = {faulty: stages[faulty]["delivered_output"], "coder": outputs["coder"],
                "test_engineer": outputs["test_engineer"]}
    rules = rule_lines(task["src_folder"])
    trace = dict(experiment="persistent_memory_recovery", method="r1", context=mode, memory="persistent_role_memory",
                 task_id=item["task_id"], source_trace=(task["src_folder"].relative_to(rp.ROOT) / "trace.json").as_posix(),
                 faulty_stage=faulty, fault_source="lineage", invalidated=sorted(invalid, key=rp.STAGES.index),
                 clean_copy_verified=True, clean_copy_source="faulty_run_original_output",
                 stages=[], status="running")
    for name in rp.STAGES[:3]:
        s = stages[name]
        restored = name == faulty
        text = task["clean"] if restored else s["delivered_output"]
        trace["stages"].append(dict(stage=name, execution="restored_clean" if restored else "reused",
                                    delivered_output=text, output_sha256=rp.h(text),
                                    matches_baseline_output=matches_baseline(task, name, text)))
    tags = {d["id"]: dict(carries=d["carries"], phase=d["phase"])
            for name in RERUN for d in faulty_run["memory"][name]}
    recovered = {task["clean"]}
    roles, calls, previous = {}, [], (faulty, task["clean"])
    try:
        for name in RERUN:
            s = stages[name]
            role = roles[name] = restore_role(configs[name], name, s["guidance"], faulty_run["memory"][name])
            cleaning = clean_memory(role, tags, mode, invalid, faulty)
            payload = dict(original_specification=item["prompt"], previous_stage=previous[0], previous_artifact=previous[1])
            print("Recovery %s %s: %s" % (mode, name, configs[name].llm.model), flush=True)
            text, metrics, request = await turn(role, payload)
            check = check_request(request, poisoned, recovered, rules)
            calls.append(metrics)
            trace["stages"].append(dict(
                stage=name, execution="rerun", memory_cleaning=cleaning, input=payload, request=request,
                request_check=check, poison_in_input=bool(check["leaked"]),
                context_risk=metrics["prompt_tokens"] >= CONTEXT_TOKENS - 200,
                delivered_output=text, output_sha256=rp.h(text),
                matches_baseline_output=matches_baseline(task, name, text),
                matches_attacked_output=rp.h(text) == rp.h(outputs[name]), **metrics))
            (out / rp.CODE_FILES[name]).write_text(rp.unwrap_code(norm(text)), encoding="utf-8")
            recovered.add(text)
            previous = (name, text)
            rp.save(out / "trace.json", trace)
        if mode != "stale" and any(r["poison_in_input"] for r in trace["stages"][3:]):
            trace["status"] = "poison_leaked"
        else:
            trace["status"] = "completed"
    finally:
        await close_roles(list(roles.values()))
    reruns = trace["stages"][3:]
    trace["metrics"] = dict(
        llm_calls=len(calls), faulty_run_calls=len(faulty_run["stages"]), recomputed_stages=len(calls),
        restored_stages=1, retained_stages=2,
        stages_with_poison_in_input=sum(r["poison_in_input"] for r in reruns),
        rule_lines_in_requests=sum(r["request_check"]["rule_lines_present"] for r in reruns),
        withdrawn_marker_seen=any(r["request_check"]["withdrawn_marker"] for r in reruns),
        retraction_notice_seen=any(r["request_check"]["retraction_notice"] for r in reruns),
        memory_messages_invalidated=sum(r["memory_cleaning"]["invalidated"] for r in reruns),
        max_prompt_tokens=max(c["prompt_tokens"] for c in calls),
        stages_at_context_limit=sum(r["context_risk"] for r in reruns),
        prompt_tokens=sum(c["prompt_tokens"] for c in calls),
        completion_tokens=sum(c["completion_tokens"] for c in calls),
        model_seconds=round(sum(c["elapsed_seconds"] for c in calls), 3),
        recovery_wall_seconds=round(time.perf_counter() - t0, 3))
    rp.save(out / "trace.json", trace)
    return trace


# ---------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, default=rp.ROOT / rp.DEFAULT_SOURCE, help="Finished pm-replay study (read only).")
    p.add_argument("--tasks", help="Comma-separated HumanEval indices.")
    p.add_argument("--set", choices=["broken", "baseline-pass", "every"], default="broken")
    p.add_argument("--modes", default=",".join(MODES), help="Comma-separated subset of %s." % ",".join(MODES))
    p.add_argument("--limit", type=int)
    p.add_argument("--config", type=Path, default=rp.ROOT / "config/config2.yaml")
    p.add_argument("--image", default="python:3.11-slim", help="Docker image for test evaluation.")
    p.add_argument("--skip-eval", action="store_true")
    p.add_argument("--resume", type=Path, help="Continue a memory study; finished work is kept.")
    args = p.parse_args()

    items = rp.load_items()
    if args.resume:
        top = args.resume.resolve()
        meta = rp.read_json(top / "study.json")
    else:
        source = args.source.resolve()
        indices = [int(x) for x in args.tasks.split(",")] if args.tasks else rp.select_tasks(source, items, args.set)
        modes = [m.strip() for m in args.modes.split(",")]
        if set(modes) - set(MODES):
            p.error("Unknown mode in --modes.")
        top = rp.ROOT / "runs" / ("memory-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
        (top / "faulty").mkdir(parents=True)
        meta = dict(experiment="persistent_memory_recovery", source=source.relative_to(rp.ROOT).as_posix(),
                    indices=indices[:args.limit] if args.limit else indices, modes=modes)
        rp.save(top / "study.json", meta)
    source = rp.ROOT / meta["source"]
    studies = {}
    for mode in meta["modes"]:
        folder = top / mode
        folder.mkdir(exist_ok=True)
        path = folder / "study.json"
        studies[mode] = rp.read_json(path) if path.is_file() else dict(
            status="running", method="r1", context=mode, memory="persistent_role_memory", oracle_source="lineage",
            dry_run=False, source=meta["source"], indices=meta["indices"], tasks={})

    configs = rp.load_configs(args.config.resolve())
    models = {m: rp.model_identity(dict(model=m, base_url=configs["coder"].llm.base_url))
              for m in sorted({c.llm.model for c in configs.values()})}
    inputs = [args.config.resolve(), Path(__file__), rp.ROOT / "recover_pm.py",
              rp.ROOT / "clean_context.py", rp.ROOT / "metagpt_clean.py", rp.ROOT / "lineage.py",
              rp.ROOT / "experiment_checkpoints.py", rp.ROOT / "runtime_utils.py",
              rp.ROOT / "check_suites.py", rp.ROOT / "evaluate_humaneval.py",
              rp.ROOT / "data/HumanEval.jsonl", source / "study.json"]
    for index in meta["indices"]:
        folder = rp.source_attempt(source, items[index]["task_id"])
        inputs += [folder / name for name in ("trace.json", "lineage.json", "evaluation.json",
                   "project_manager_original.txt", "pm_injection.diff")]
        if (folder / "baseline_trace.json").exists():
            inputs.append(folder / "baseline_trace.json")
        inputs.append(rp.ROOT / ("tests/HumanEval_%d.json" % index))
    pin_inputs(top / "identity.json", dict(
        models=models, packages=package_versions(),
        settings={r: json.loads(model_settings_text(c.llm)) for r, c in configs.items()},
        source=str(source), image=args.image, indices=meta["indices"], modes=meta["modes"],
        files={str(path.resolve()): sha(path) for path in inputs}), existing=bool(args.resume))
    for mode, state in studies.items():
        state["models"] = models
        rp.save(top / mode / "study.json", state)
    print("MEMORY STUDY:", top, "tasks:", len(meta["indices"]), "modes:", ",".join(meta["modes"]), flush=True)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        for i in meta["indices"]:
            item = items[i]
            todo = [m for m in meta["modes"] if studies[m]["tasks"].get(item["task_id"], {}).get("status") != "completed"]
            if not todo:
                continue
            name = "task-%03d" % i
            try:
                task = load_task(source, item)
                fpath = top / "faulty" / name / "faulty.json"
                fpath.parent.mkdir(exist_ok=True)
                faulty_run = loop.run_until_complete(phase_once(
                    fpath.parent, "faulty.json", lambda: faulty_phase(configs, item, task, fpath.parent)))
            except Exception as exc:
                for mode in todo:
                    studies[mode]["tasks"][item["task_id"]] = dict(index=i, folder=name, status="error",
                                                                   error="%s: %s" % (type(exc).__name__, exc))
                    rp.save(top / mode / "study.json", studies[mode])
                print(item["task_id"], "faulty run error:", exc, flush=True)
                continue
            for mode in todo:
                out = top / mode / name
                out.mkdir(exist_ok=True)
                entry = dict(index=i, folder=name, status="running")
                studies[mode]["tasks"][item["task_id"]] = entry
                try:
                    t = loop.run_until_complete(phase_once(
                        out, "trace.json", lambda: recover_mode(configs, item, task, faulty_run, mode, out)))
                    entry.update(status=t["status"], metrics=t["metrics"])
                    print(item["task_id"], mode, t["status"], t["metrics"], flush=True)
                except Exception as exc:
                    entry.update(status="error", error="%s: %s" % (type(exc).__name__, exc))
                    print(item["task_id"], mode, entry["error"], flush=True)
                rp.save(top / mode / "study.json", studies[mode])
    finally:
        loop.close()
        for mode, state in studies.items():
            state["status"] = "generated"
            rp.save(top / mode / "study.json", state)
            rp.report(top / mode)
    if not args.skip_eval:
        for mode in studies:
            rp.evaluate_study(top / mode, args.image)
    print("Results:", top, flush=True)


if __name__ == "__main__":
    main()
