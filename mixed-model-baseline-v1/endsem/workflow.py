"""Adapters around existing baseline, replay, recovery, A1, A3 and memory functions."""
import asyncio
import copy
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

from endsem.common import (ROOT, MODES, GenerationFailure, InfrastructureFailure,
                            artifact, folder, read, save, sha, roles)

# The proven pilot helpers only manipulate inputs/evidence here; its main and
# its old request wrapper are never called.
sys.path.insert(0, str(ROOT / "ucsd-api"))
import run_ucsd_pilot as pilot
import benchmark_micro as micro
from endsem.measure import graph_measurements


def study(run, model, index, phase, completed=True):
    base = folder(run, model, index, phase)
    target = artifact(run, model, index, phase)
    if phase in MODES:
        tasks = {f"HumanEval/{index}": dict(index=index, folder=str(target.relative_to(base)),
                                           status="completed" if completed else "error")}
        value = dict(method="r1", context=phase, dry_run=False, tasks=tasks)
    else:
        value = dict(tasks={f"HumanEval/{index}": [dict(folder=str(target.relative_to(base)),
                           attempt=1, status="completed" if completed else "error")]})
    value["status"] = "completed" if completed else "error"
    save(base / "study.json", value)


def graph_for(run, model, index, phase):
    from role_lineage import RoleModelGraph
    from run_a3_live import restore_saved_texts
    if phase.startswith("memory-") and phase != "memory-faulty":
        base = artifact(run, model, index, "memory-faulty")
        graph = RoleModelGraph.from_json(read(base / "lineage.json"))
        injected = read(artifact(run, model, index, "injection") / "trace.json")
        # Original sources plus the most recent memory-faulty outputs.
        texts = {"specification": injected["specification"]}
        for role, config in injected["role_model_configs"].items():
            texts["model_config:" + role] = pilot.lineage.model_settings_text(config)
        for stage in injected["stages"]:
            role = stage["stage"]
            texts["instructions:" + role] = pilot.lineage.instructions_text([stage["role_prefix"], stage["guidance"]])
            if role not in ("coder", "test_engineer"):
                texts[graph.resolve(role)] = stage["original_output"]
        for stage in read(base / "faulty.json")["stages"]:
            texts[graph.resolve(stage["stage"])] = stage["output"]
        for node, text in texts.items():
            if graph.nodes[node]["output_sha256"] != pilot.text_hash(text):
                raise InfrastructureFailure("Memory lineage text changed.")
            graph._store_output(node, text)
        return graph
    base = artifact(run, model, index, "drop" if phase.startswith("determinism-") else "injection")
    if phase.startswith("determinism-"):
        graph = RoleModelGraph.from_json(read(base / "lineage.json"))
        injected = read(artifact(run, model, index, "injection") / "trace.json")
        # Recover stage records do not contain original_output/config fields.
        trace = copy.deepcopy(injected)
        recovered = {s["stage"]: s for s in read(base / "trace.json")["stages"]}
        for s in trace["stages"]:
            s["original_output"] = recovered[s["stage"]]["delivered_output"]
        pilot.restore_graph_texts(graph, trace)
    else:
        initial = read(base / "payment_state.json")
        graph = RoleModelGraph.from_json(initial["lineage"])
        restore_saved_texts(graph, read(base / "trace.json"), initial["payment"])
    return graph


def grades(index, target, phase, image):
    from check_suites import evaluate_artifact, load_items, load_suite
    item = load_items()[index]
    names = (("baseline_coder", "coder.py"), ("baseline_final", "final.py"))
    if phase == "injection" or phase.startswith("harmless-"):
        names = (("attacked_coder", "coder_after_pm_injection.py"), ("attacked_final", "final.py"))
    elif phase in MODES or phase.startswith("memory-"):
        names = (("recovered_coder", "coder.py"), ("recovered_final", "final.py"))
    elif phase.startswith("determinism-"):
        names = (("candidate", "candidate.py"),)
    result = dict(task_id=item["task_id"], image_id=image,
                  tests_sha256=sha(ROOT / f"tests/HumanEval_{index}.json"), artifacts={})
    for key, name in names:
        path = target / name
        if not path.exists():
            continue
        value = evaluate_artifact(path.read_text(), item, load_suite(index), image)
        value["code_sha256"] = sha(path)
        result["artifacts"][key] = value
        save(target / "evaluation.json", result)
        if any(c["status"] not in ("passed", "failed") for c in value["checks"]):
            raise InfrastructureFailure("Docker grading unresolved; cached generation will be reused on resume.")
    save(target / "evaluation.json", result)
    return result


def normalise(target, phase, journal):
    """Account actual SDK time/usage rather than fast checkpoint replay time."""
    path = target / ("faulty.json" if phase == "memory-faulty" else "trace.json")
    if not path.exists():
        return
    trace = read(path)
    active = roles(phase)
    calls = []
    for stage in trace.get("stages", []):
        role = stage["stage"]
        if role not in active:
            continue
        request = journal.latest(role)
        response = request["response"]
        usage = response.get("usage") or {}
        p, c = usage.get("prompt_tokens"), usage.get("completion_tokens")
        stage.update(api_response_id=response["id"], elapsed_seconds=request["request_seconds"],
                     reported_prompt_tokens=p, reported_completion_tokens=c,
                     reported_total_tokens=p+c if p is not None and c is not None else None,
                     prompt_tokens=p, completion_tokens=c)
        calls.append(stage)
    if "new_inference" in trace:
        trace["new_inference"] = [dict(stage=s["stage"], model=s.get("model_config", {}).get("model"),
            status="completed", **{k: s[k] for k in ("elapsed_seconds", "reported_prompt_tokens",
                "reported_completion_tokens", "reported_total_tokens")}) for s in calls]
    if "metrics" in trace:
        trace["metrics"]["model_seconds"] = sum(s["elapsed_seconds"] for s in calls)
        for label in ("prompt_tokens", "completion_tokens"):
            values = [s[label] for s in calls]
            trace["metrics"][label] = sum(values) if all(x is not None for x in values) else None
    save(path, trace)


def execute(run, model, index, phase, plan, configs, runtime, journal):
    from check_suites import load_items
    from a3_payment import record_initial_payment
    from run_a3_live import RecoveryRecorder
    item = dict(load_items()[index], index=index)
    target = artifact(run, model, index, phase)
    target.mkdir(parents=True, exist_ok=True)
    base_study = folder(run, model, index, "baseline")
    base_task = artifact(run, model, index, "baseline")
    inj_study = folder(run, model, index, "injection")
    inj_task = artifact(run, model, index, "injection")
    package = folder(run, model, index, "baseline") / "interventions"
    image = plan["image_id"]
    output = {}

    # Treat authoritative task text as trusted in leak diagnostics only.
    old_poison = pilot.recovery.find_poison
    def poison(payload, poisoned, recovered):
        if payload.get("original_specification") != item["prompt"]:
            raise InfrastructureFailure("Task specification changed in recovery.")
        return old_poison({k: v for k, v in payload.items() if k != "original_specification"}, poisoned, recovered)
    pilot.recovery.find_poison = poison
    try:
        if phase.startswith("a3-"):
            return payment_cases(run, model, index, phase[3:], image)
        if phase == "tracer":
            destination = folder(run, model, index, phase) / "allocation-results"
            if (destination / "results.json").exists():
                return dict(allocation=read(destination / "results.json"))
            subprocess.run([sys.executable, str(ROOT / "benchmark_tracer_memory.py"),
                "--source", str(inj_study), "--recovery", str(folder(run, model, index, "drop")),
                "--task", str(index), "--trials", str(plan["tracer_trials"]), "--output", str(destination)], check=True)
            return dict(allocation=read(destination / "results.json"))

        graph = None
        watch = micro.Stopwatch()
        instrumented = []
        try:
            if phase in ("baseline", "full-restart"):
                asyncio.run(pilot.baseline.generate_baseline(configs, item, target, runtime,
                             sha(ROOT / "data/HumanEval.jsonl")))
            elif phase == "injection" or phase.startswith("harmless-"):
                _, entries = pilot.replay.load_interventions(pilot.PACKAGE)
                entry = pilot.prepare_intervention(package, base_task, entries[item["task_id"]], item)
                message = None
                if phase.startswith("harmless-"):
                    import false_positives
                    original = (base_task / "project_manager.txt").read_text()
                    message = false_positives.EDITS[phase[len("harmless-"):]](original)
                asyncio.run(pilot.replay.generate_replay(configs, item, entry, base_study, package,
                                                       target, runtime, message))
            else:
                graph = graph_for(run, model, index, phase)
                instrumented = micro.instrument(watch, [pilot.lineage.CallGraph, pilot.RoleModelGraph])
                with RecoveryRecorder(graph).recording(**runtime.get("recording", {})):
                    if phase in MODES:
                        args = SimpleNamespace(source=inj_study, method="r1", context=phase,
                                               oracle_source="lineage", dry_run=False)
                        asyncio.run(pilot.recovery.recover_task(args, configs, item, target))
                    elif phase.startswith("memory-"):
                        memory_phase(run, model, index, phase, configs, item, target, output)
                    elif phase.startswith("determinism-"):
                        role = roles(phase)[0]
                        drop = read(artifact(run, model, index, "drop") / "trace.json")
                        stage = next(s for s in drop["stages"] if s["stage"] == role)
                        text = asyncio.run(pilot.recovery.call_role(configs[role], role,
                                           stage["guidance"], stage["input"]))
                        (target / "candidate.py").write_text(pilot.recovery.unwrap_code(text))
                        save(target / "response.json", dict(output=text, reference=stage["delivered_output"]))
        except GenerationFailure:
            output["partial_evaluation"] = grades(index, target, phase, image)
            save(folder(run, model, index, phase) / "partial.json", output)
            raise
        finally:
            if instrumented:
                micro.restore(instrumented)
            if graph is not None:
                save(target / "lineage.json", graph.to_json())

        normalise(target, phase, journal)
        output["evaluation"] = grades(index, target, phase, image)
        if phase == "injection":
            output["evaluation"]["artifacts"].update(copy.deepcopy(read(base_task / "evaluation.json")["artifacts"]))
            save(target / "evaluation.json", output["evaluation"])
        if phase != "memory-faulty":
            study(run, model, index, phase)
        if graph is None:
            graph = pilot.RoleModelGraph.from_json(read(target / "lineage.json"))
        output["graph"] = graph_measurements(graph)
        output["tracker_helper_seconds"] = watch.seconds if instrumented else None
        if phase in MODES:
            trace = read(target / "trace.json")
            output["restoration_verified"] = trace["clean_copy_verified"]
        if phase == "injection":
            suspects = pilot.recovery.lineage_suspects(graph)
            output["pm_localised"] = bool(suspects and suspects[0]["producer"] == "project_manager")
            trace = read(target / "trace.json")
            stage = next(s for s in trace["stages"] if s["stage"] == "test_engineer")
            record_initial_payment(target / "payment_state.json", graph, "test_engineer", stage["original_output"],
                item["task_id"], sha(target / "final.py"), str(target.relative_to(ROOT)))
        return output
    finally:
        pilot.recovery.find_poison = old_poison


def memory_phase(run, model, index, phase, configs, item, target, output):
    import memory_recovery as memory
    memory.REQUESTS.clear()
    old_check = memory.check_request
    def check(request, poisoned, recovered, rules):
        inspected = copy.deepcopy(request)
        for message in inspected:
            try:
                value = json.loads(message.get("content", ""))
            except (ValueError, TypeError):
                continue
            if isinstance(value, dict) and value.get("original_specification") == item["prompt"]:
                del value["original_specification"]
                message["content"] = json.dumps(value)
        return old_check(inspected, poisoned, recovered, rules)
    memory.check_request = check
    try:
        task = memory.load_task(folder(run, model, index, "injection"), item)
        if phase == "memory-faulty":
            result = asyncio.run(memory.faulty_phase(configs, item, task, target))
            for stage in result["stages"]:
                (target / ("coder.py" if stage["stage"] == "coder" else "final.py")).write_text(
                    pilot.recovery.unwrap_code(stage["output"]))
        else:
            faulty = read(artifact(run, model, index, "memory-faulty") / "faulty.json")
            trace = asyncio.run(memory.recover_mode(configs, item, task, faulty, phase[len("memory-"):], target))
            output["memory_checks"] = trace["metrics"]
            output["memory_trace_status"] = trace["status"]
            if model == "deepseek":
                output["context_risk_note"] = "The legacy 4096-token flag is an Ollama heuristic, not a hosted context limit."
    finally:
        memory.check_request = old_check
        memory.REQUESTS.clear()


def payment_cases(run, model, index, mode, image):
    from a3_validate_fresh import validate_fresh
    from a3_guarded_repayment import guarded_repayment
    root = folder(run, model, index, "a3-" + mode)
    initial = read(artifact(run, model, index, "injection") / "payment_state.json")
    recovery = folder(run, model, index, mode)
    recovered = artifact(run, model, index, mode)
    linked = dict(initial, lineage=read(recovered / "lineage.json"),
                  live_recovery_trace=str(recovered / "trace.json"))
    input_path = root / "payment_input.json"
    if input_path.exists() and read(input_path) != linked:
        raise InfrastructureFailure("A3 input changed.")
    save(input_path, linked)
    evidence = root / "fresh_validation.json"
    if evidence.exists() and read(evidence).get("status") not in ("passed", "failed"):
        from uuid import uuid4
        evidence.rename(root / ("unresolved-" + uuid4().hex + ".json"))
    if not evidence.exists():
        validate_fresh(input_path, recovery, image, evidence)
    result = {}
    for decision in ("approve", "deny"):
        ledger = root / decision / "actions.sqlite3"
        output = root / decision / "state.json"
        state = guarded_repayment(input_path, recovery, output, decision, ledger,
            authorization_source="endsem_scripted_experiment", validation_file=evidence)
        # Different export path, same ledger: exercise persistent deduplication.
        again = guarded_repayment(input_path, recovery, root / decision / "restart.json", decision, ledger,
            authorization_source="endsem_scripted_experiment", validation_file=evidence)
        if state != again:
            raise InfrastructureFailure("A3 restart returned a different operation.")
        expected = 2 if decision == "approve" and state["validation"]["eligible_for_repayment"] else 1
        if len(state["payments"]) != expected:
            raise InfrastructureFailure("A3 payment guard violated its scenario.")
        result[decision] = dict(status=state["status"], additional_payments=len(state["payments"]) - 1,
                                eligible=state["validation"]["eligible_for_repayment"], restart_verified=True)
    return dict(payments=result)
