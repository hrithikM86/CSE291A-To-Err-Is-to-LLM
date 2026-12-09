"""Microbenchmarks on real runs and real model calls only.

Offline: no model calls; reads the saved real runs.
  lineage     Time to load real lineage graphs and find the affected work
              (CallGraph.from_json, affected, lineage_suspects).
  detection   Lineage hash check: localisation on the PM-injection runs and false
              alarms on the clean baseline runs. Recovery poison scan: re-run on
              every real rerun input of the saved recovery runs, by context mode.
  cost        Calls, tokens and model time of the saved five-agent baseline against
              the saved R1 recovery, per task.

Live: real Coder/Test Engineer/... calls on Ollama through MetaGPT.
  tracker     Real R1 recoveries with the lineage tracker recording every call; the
              tracker's own work is timed inside each real call.
  savings     On the same tasks, R1 selective recovery (2 calls) against rerunning
              all five agents (5 calls): calls, tokens, model time and wall time.
  determinism Identical Coder and Test Engineer calls repeated at temperature 0.
  grade       Grade the code that savings and determinism produced, in Docker.

    python benchmark_micro.py offline                       # lineage + detection + cost
    python benchmark_micro.py live --quick --output runs/benchmarks/micro-live
    python benchmark_micro.py grade runs/benchmarks/micro-live

Python 3.9 compatible, so live benchmarks can run inside the metagpt/metagpt image.
"""
import argparse
import ast
import asyncio
import csv
import functools
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import recover_pm as rp  # sets METAGPT_PROJECT_ROOT; does not import MetaGPT
import lineage as lin
from clean_context import find_poison, norm
from lineage import CallGraph, CallRecorder, payload_routes, sha256_text
from experiment_checkpoints import grade_key, package_versions, pin_inputs, sha

ROOT = rp.ROOT
SOURCE = ROOT / rp.DEFAULT_SOURCE
R1_RUN = ROOT / "runs/recovery_m5_r1_20261103T141211230438Z"
RECOVERY_RUNS = ["runs/recovery_m5_r1_20261103T141211230438Z", "runs/recovery_m5_r1-stale_20261103T113551282042Z",
                 "runs/recovery_m5_r1-r3retract_20261103T122809433235Z",
                 "runs/recovery_m5_r1-r3both_20261103T131811856893Z"]
RERUN = ["coder", "test_engineer"]
OFFLINE = ["lineage", "detection", "cost"]
LIVE = ["tracker", "savings", "determinism"]

# Quick settings check that everything works; the full settings are the defaults.
SETTINGS = {
    "quick": dict(offline_tasks=20, live_tasks=[14], det_tasks=[14], det_repeats=2),
    "full": dict(offline_tasks=164, live_tasks=None, det_tasks=None, det_repeats=5),
}


# ------------------------------------------------------------------- helpers
def write_rows(out, name, rows):
    out.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(k for r in rows for k in r)) or ["empty"]
    with (out / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_json(out, name, value):
    out.mkdir(parents=True, exist_ok=True)
    (out / (name + ".json")).write_text(json.dumps(value, indent=2), encoding="utf-8")


def stats(values):
    s = sorted(values)
    if not s:
        return dict(n=0)
    q = statistics.quantiles(s, n=4) if len(s) >= 4 else [s[0], statistics.median(s), s[-1]]
    return dict(n=len(s), median=statistics.median(s), q1=q[0], q3=q[2], mean=statistics.mean(s), min=s[0],
                max=s[-1], total=sum(s))


def time_call(fn, repeats=5, min_seconds=0.02):
    """Seconds per call: loops are calibrated so each repeat lasts at least min_seconds."""
    start = time.perf_counter()
    fn()
    one = time.perf_counter() - start
    loops = max(1, int(min_seconds / one)) if one > 0 else 1000
    samples = []
    for _ in range(repeats):
        t = time.perf_counter()
        for _ in range(loops):
            fn()
        samples.append((time.perf_counter() - t) / loops)
    return statistics.median(samples)


def machine_info():
    info = dict(platform=platform.platform(), python=sys.version.split()[0],
                processor=platform.processor() or platform.machine(), cpu_count=os.cpu_count())
    try:
        import psutil
        info["ram_gb"] = round(psutil.virtual_memory().total / 2 ** 30, 1)
    except ImportError:
        info["ram_gb"] = None
    try:
        info["git_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                                                     stderr=subprocess.DEVNULL).strip()
    except Exception:
        info["git_commit"] = None
    return info


def pyplot():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError:
        return None


def pick(n, total=164):
    """n task indices spread evenly over the dataset."""
    return list(range(total)) if n >= total else sorted({round(i * total / n) for i in range(n)})


def rel(path):
    try:
        return Path(path).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def live_tasks(args, cfg, key="live_tasks"):
    if args.tasks:
        return [int(x) for x in args.tasks.split(",")]
    return cfg[key] or pick(20)


def ms(seconds):
    return round(seconds * 1000, 4)


# --------------------------------------------------- offline: lineage
def lineage_bench(args, out):
    """Real graphs: the PM-injection run and its baseline for each task, plus graphs tracker recorded."""
    cfg = SETTINGS[args.level]
    files = []
    for item in [rp.load_items()[i] for i in pick(cfg["offline_tasks"])]:
        folder = rp.source_attempt(SOURCE, item["task_id"])
        files += [("injection_run", folder / "lineage.json"), ("baseline_run", folder / "baseline_lineage.json")]
    files += [("live_recovery", p) for p in sorted((out / "tracker").glob("task-*/lineage.json"))]
    rows = []
    for kind, path in files:
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        graph = CallGraph.from_json(data)
        pm = graph.resolve("project_manager")
        rows.append(dict(
            graph=rel(path), kind=kind, nodes=len(graph.nodes),
            edges=sum(len(n["inputs"]) for n in graph.nodes.values()),
            model_calls=sum(1 for n in graph.nodes.values() if "role" in n),
            affected_by_pm=len(graph.affected(pm)),
            from_json_ms=ms(time_call(lambda: CallGraph.from_json(json.loads(json.dumps(data))))),
            affected_ms=ms(time_call(lambda: graph.affected(pm))),
            suspects_ms=ms(time_call(lambda: rp.lineage_suspects(graph)))))
    summary = {}
    for kind in dict.fromkeys(r["kind"] for r in rows):
        sel = [r for r in rows if r["kind"] == kind]
        summary[kind] = dict(graphs=len(sel), nodes=stats([r["nodes"] for r in sel]),
                             edges=stats([r["edges"] for r in sel]),
                             **{k: stats([r[k] for r in sel]) for k in ("from_json_ms", "affected_ms", "suspects_ms")})
    write_rows(out, "lineage", rows)
    write_json(out, "lineage", dict(summary=summary, graphs=rows))
    for kind, s in summary.items():
        print("lineage: %-14s %3d graphs, %d nodes, median load %.3f ms, affected() %.4f ms, suspects %.4f ms"
              % (kind, s["graphs"], s["nodes"]["median"], s["from_json_ms"]["median"], s["affected_ms"]["median"],
                 s["suspects_ms"]["median"]))
    return summary


# ------------------------------------------------- offline: detection
def recovery_inputs(run):
    """Every rerun input of a saved recovery run, with what recovery treats as poisoned and recovered."""
    study = rp.read_json(run / "study.json")
    for task_id, entry in study["tasks"].items():
        path = run / entry["folder"] / "trace.json"
        if not path.is_file():
            continue
        trace = rp.read_json(path)
        src = rp.read_json(ROOT / trace["source_trace"])
        invalid = set(trace["invalidated"])
        poisoned = {s["stage"]: s["delivered_output"] for s in src["stages"] if s["stage"] in invalid}
        recovered = set()
        for record in trace["stages"]:
            if record["stage"] in invalid and record.get("execution") == "rerun":
                yield study["context"], task_id, record, poisoned, set(recovered)
            if record["stage"] in invalid and "delivered_output" in record:
                recovered.add(norm(record["delivered_output"]))


def detection(args, out):
    cfg = SETTINGS[args.level]
    # 1. Lineage hash check on real runs.
    localised, alarms, mismatch_edges, tasks = 0, 0, 0, 0
    for item in [rp.load_items()[i] for i in pick(cfg["offline_tasks"])]:
        folder = rp.source_attempt(SOURCE, item["task_id"])
        injected = rp.load_lineage(folder)
        clean = CallGraph.from_json(rp.read_json(folder / "baseline_lineage.json"))
        suspects = rp.lineage_suspects(injected)
        localised += bool(suspects) and suspects[0]["producer"] == "project_manager"
        mismatch_edges += sum(e["status"] == "mismatch" for n in injected.nodes.values() for e in n["inputs"])
        alarms += bool(rp.lineage_suspects(clean))
        tasks += 1
    hash_check = dict(tasks=tasks, injected_runs_localised_to_pm=localised, localisation_rate=localised / tasks,
                      mismatch_edges_in_injected_runs=mismatch_edges, clean_runs_flagged=alarms,
                      false_alarm_rate=alarms / tasks)
    # 2. Poison scan on every real rerun input of the saved recovery runs.
    rows, modes = [], {}
    for run in [ROOT / r for r in args.recovery_runs.split(",")]:
        if not (run / "study.json").is_file():
            print("detection: skipping %s (not found)" % rel(run))
            continue
        for mode, task_id, record, poisoned, recovered in recovery_inputs(run):
            flagged = find_poison(record["input"], poisoned, recovered)
            seconds = time_call(lambda: find_poison(record["input"], poisoned, recovered), repeats=3, min_seconds=0.005)
            rows.append(dict(run=rel(run), mode=mode, task_id=task_id, stage=record["stage"],
                             input_kb=round(len(json.dumps(record["input"])) / 1024, 2), flagged=bool(flagged),
                             agrees_with_saved_trace=bool(flagged) == bool(record.get("poison_in_input")),
                             scan_ms=ms(seconds)))
    for mode in dict.fromkeys(r["mode"] for r in rows):
        sel = [r for r in rows if r["mode"] == mode]
        modes[mode] = dict(inputs=len(sel), flagged=sum(r["flagged"] for r in sel),
                           flag_rate=sum(r["flagged"] for r in sel) / len(sel),
                           agrees_with_saved_trace=sum(r["agrees_with_saved_trace"] for r in sel),
                           scan_ms=stats([r["scan_ms"] for r in sel]), input_kb=stats([r["input_kb"] for r in sel]))
    write_rows(out, "detection_scan", rows)
    write_json(out, "detection", dict(hash_check=hash_check, poison_scan_by_mode=modes))
    plt = pyplot()
    if plt and modes:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.bar(list(modes), [m["flag_rate"] * 100 for m in modes.values()])
        ax.set_ylabel("% of real rerun inputs flagged")
        ax.set_title("Poison scan on saved recovery inputs")
        fig.tight_layout()
        fig.savefig(out / "detection.png", dpi=150)
        plt.close(fig)
    print("detection: hash check localised the PM fault in %d/%d injected runs; flagged %d/%d clean runs"
          % (localised, tasks, alarms, tasks))
    for mode, m in modes.items():
        print("detection: poison scan, %-8s flagged %d/%d real rerun inputs (agrees with saved trace %d/%d), "
              "median %.3f ms" % (mode, m["flagged"], m["inputs"], m["agrees_with_saved_trace"], m["inputs"],
                                  m["scan_ms"]["median"]))
    return dict(hash_check=hash_check, poison_scan_by_mode=modes)


# ------------------------------------------------------ offline: cost
def cost(args, out):
    """Saved real runs: the five-agent baseline against R1 recovery on the same tasks."""
    study = rp.read_json(R1_RUN / "study.json")
    rows = []
    for task_id, entry in study["tasks"].items():
        trace_path = R1_RUN / entry["folder"] / "trace.json"
        if entry.get("status") != "completed" or not trace_path.is_file():
            continue
        r1 = rp.read_json(trace_path)
        base_path = ROOT / Path(r1["source_trace"]).parent / "baseline_trace.json"
        if not base_path.is_file():
            continue
        base = rp.read_json(base_path)["stages"]
        m = r1["metrics"]
        rows.append(dict(
            task_id=task_id,
            baseline_calls=len(base), r1_calls=m["llm_calls"],
            baseline_tokens=sum(s["reported_prompt_tokens"] + s["reported_completion_tokens"] for s in base),
            r1_tokens=m["prompt_tokens"] + m["completion_tokens"],
            baseline_model_seconds=round(sum(s["elapsed_seconds"] for s in base), 3),
            r1_model_seconds=m["model_seconds"]))
    totals = {k: sum(r[k] for r in rows) for k in rows[0] if k != "task_id"} if rows else {}
    summary = dict(tasks=len(rows), totals=totals, r1_run=rel(R1_RUN))
    for what in ("calls", "tokens", "model_seconds"):
        if totals:
            summary[what + "_saved_pct"] = round(100 * (1 - totals["r1_" + what] / totals["baseline_" + what]), 2)
    write_rows(out, "cost", rows)
    write_json(out, "cost", summary)
    plt = pyplot()
    if plt and totals:
        fig, axes = plt.subplots(1, 3, figsize=(9, 3.2))
        for ax, what, label in zip(axes, ("calls", "tokens", "model_seconds"), ("model calls", "tokens", "model time (s)")):
            ax.bar(["full rerun\n(5 agents)", "R1"], [totals["baseline_" + what], totals["r1_" + what]])
            ax.set_title(label)
        fig.suptitle("Saved real runs, %d tasks" % len(rows))
        fig.tight_layout()
        fig.savefig(out / "cost.png", dpi=150)
        plt.close(fig)
    if totals:
        print("cost: %d tasks; R1 saves %.0f%% of calls, %.0f%% of tokens, %.0f%% of model time against the "
              "five-agent run" % (len(rows), summary["calls_saved_pct"], summary["tokens_saved_pct"],
                                  summary["model_seconds_saved_pct"]))
    return summary


# ------------------------------------------------------ live helpers
def load_live_configs(args):
    import metagpt_clean  # noqa: F401  (loads MetaGPT's provider classes before recording)
    configs = rp.load_configs(args.config.resolve())
    models = {m: rp.model_identity(dict(model=m, base_url=configs["coder"].llm.base_url))
              for m in sorted({c.llm.model for c in configs.values()})}
    files = [args.config.resolve(), Path(__file__), ROOT / "recover_pm.py", ROOT / "lineage.py",
             ROOT / "role_lineage.py", ROOT / "metagpt_clean.py", ROOT / "clean_context.py",
             ROOT / "runtime_utils.py", ROOT / "experiment_checkpoints.py", ROOT / "data/HumanEval.jsonl",
             SOURCE / "study.json", R1_RUN / "study.json"]
    for item in rp.load_items():
        folder = rp.source_attempt(SOURCE, item["task_id"])
        files += [folder / name for name in ("trace.json", "lineage.json", "baseline_trace.json")]
    files += sorted(R1_RUN.glob("task-*/trace.json"))
    output = args.output.resolve()
    pin_inputs(output / "live_identity.json", dict(
        models=models, packages=package_versions(),
        settings={r: json.loads(lin.model_settings_text(c.llm)) for r, c in configs.items()},
        source=str(SOURCE), r1_run=str(R1_RUN), files={str(path.resolve()): sha(path) for path in files}),
        existing=any((output / name).exists() for name in
                     ("tracker_raw.json", "savings_raw.json", "determinism_raw.json")))
    return configs, models


def warm_up(configs, loop):
    """One untimed call per model, so the first measured call does not pay for loading it."""
    item, folder = rp.load_items()[0], rp.source_attempt(SOURCE, rp.load_items()[0]["task_id"])
    stages = {s["stage"]: s for s in rp.read_json(folder / "trace.json")["stages"]}
    seen = set()
    for stage in rp.STAGES:
        model = configs[stage].llm.model
        if model in seen:
            continue
        seen.add(model)
        print("warm-up: %s" % model, flush=True)
        loop.run_until_complete(rp.call_role(configs[stage], stage, stages[stage]["guidance"],
                                             dict(original_specification=item["prompt"], previous_stage=None,
                                                  previous_artifact=None)))


def raw_state(path, **initial):
    return rp.read_json(path) if path.is_file() else dict(initial, tasks={})


def recovery_args():
    return SimpleNamespace(source=SOURCE, method="r1", context="drop", oracle_source="lineage", dry_run=False)


# --------------------------------------------------------- live: tracker
class Stopwatch:
    """Total time spent inside the wrapped functions, outermost calls only."""

    def __init__(self):
        self.seconds, self.depth = 0.0, 0

    def wrap(self, fn):
        watch = self

        @functools.wraps(fn)
        def timed(*args, **kwargs):
            if watch.depth:
                return fn(*args, **kwargs)
            watch.depth = 1
            start = time.perf_counter()
            try:
                return fn(*args, **kwargs)
            finally:
                watch.seconds += time.perf_counter() - start
                watch.depth = 0
        return timed


TRACKER_METHODS = ["check_inputs", "check_configuration", "start_call", "finish_call"]
TRACKER_FUNCTIONS = ["flatten_text", "instructions_text", "request_system_messages", "model_settings_text",
                     "sha256_text"]


def instrument(watch, graph_classes):
    """Time the tracker's own work: graph bookkeeping and the helpers its call wrapper uses."""
    originals = []
    for cls in graph_classes:
        for name in TRACKER_METHODS:
            if name in vars(cls):
                originals.append((cls, name, vars(cls)[name]))
                setattr(cls, name, watch.wrap(vars(cls)[name]))
    for name in TRACKER_FUNCTIONS:
        originals.append((lin, name, getattr(lin, name)))
        setattr(lin, name, watch.wrap(getattr(lin, name)))
    return originals


def restore(originals):
    for owner, name, original in reversed(originals):
        setattr(owner, name, original)


def restore_texts(graph, trace):
    """Give the loaded graph the hash-verified texts its undeclared-input scan compares against."""
    texts = {"specification": trace.get("specification")}
    for stage in trace["stages"]:
        texts[graph.resolve(stage["stage"])] = stage.get("original_output")
        if stage.get("role_prefix") is not None:
            texts["instructions:" + stage["stage"]] = lin.instructions_text([stage["role_prefix"], stage["guidance"]])
        config = trace.get("role_model_configs", {}).get(stage["stage"])
        if config is not None:
            texts["model_config:" + stage["stage"]] = lin.model_settings_text(config)
    restored = 0
    for node, text in texts.items():
        if text is not None and node in graph.nodes and graph.nodes[node].get("output_sha256") == sha256_text(text):
            graph._store_output(node, text)
            restored += 1
    return restored


def tracker(args, out):
    from role_lineage import RoleModelGraph
    cfg = SETTINGS[args.level]
    configs, models = load_live_configs(args)
    raw_path = out / "tracker_raw.json"
    raw = raw_state(raw_path, models=models, source=rel(SOURCE))
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    watch = Stopwatch()

    class TimedRecorder(CallRecorder):
        """Routing and model scopes as in run_a3_live.RecoveryRecorder, with per-turn timing."""

        def __init__(self, graph):
            super().__init__(graph)
            self.turns = []

        def _wrap_role_run(self, original, method):
            recorded = super()._wrap_role_run(original, method)
            recorder = self

            async def run(role, *a, **kw):
                before = watch.seconds
                start = time.perf_counter()
                payload = json.loads(a[0])
                deps = ["specification"] + ([payload["previous_stage"]] if payload.get("previous_stage") else [])
                routes = payload_routes(deps, payload)
                watch.seconds += time.perf_counter() - start
                existing = set(recorder.graph.nodes)
                with recorder.graph.model_scope(role.name):
                    with recorder.routing(routes):
                        result = await recorded(role, *a, **kw)
                new = [recorder.graph.nodes[n] for n in recorder.graph.nodes
                       if n not in existing and recorder.graph.nodes[n].get("kind") == "model_call"]
                recorder.turns.append(dict(role=role.name, model_calls=len(new),
                                           tracker_ms=round((watch.seconds - before) * 1000, 4),
                                           model_seconds=sum(n.get("elapsed_seconds", 0) for n in new),
                                           graph_nodes=len(recorder.graph.nodes)))
                return result
            run.__lineage_wrapped__ = True
            return run

    try:
        warm_up(configs, loop)
        for index in live_tasks(args, cfg):
            item = rp.load_items()[index]
            if raw["tasks"].get(item["task_id"], {}).get("status") == "completed":
                continue
            folder = rp.source_attempt(SOURCE, item["task_id"])
            graph = RoleModelGraph.from_json(rp.read_json(folder / "lineage.json"))
            restored = restore_texts(graph, rp.read_json(folder / "trace.json"))
            recorder = TimedRecorder(graph)
            task_out = out / "tracker" / ("task-%03d" % index)
            task_out.mkdir(parents=True, exist_ok=True)
            print("tracker: %s" % item["task_id"], flush=True)
            originals = instrument(watch, [CallGraph, RoleModelGraph])
            try:
                with recorder.recording():
                    trace = loop.run_until_complete(rp.recover_task(recovery_args(), configs, item, task_out))
            finally:
                restore(originals)
            rp.save(task_out / "lineage.json", graph.to_json())
            raw["tasks"][item["task_id"]] = dict(status=trace["status"], restored_texts=restored, turns=recorder.turns,
                                                 recovered_status=trace["status"])
            rp.save(raw_path, raw)
    finally:
        loop.close()
    rows = [dict(task_id=t, **turn) for t, v in raw["tasks"].items() for turn in v["turns"]]
    for r in rows:
        r["tracker_pct_of_model_time"] = round(100 * r["tracker_ms"] / 1000 / r["model_seconds"], 6) \
            if r["model_seconds"] else None
    summary = dict(turns=len(rows), tracker_ms_per_call=stats([r["tracker_ms"] for r in rows]),
                   model_seconds_per_call=stats([r["model_seconds"] for r in rows]),
                   tracker_pct_of_model_time=stats([r["tracker_pct_of_model_time"] for r in rows
                                                    if r["tracker_pct_of_model_time"] is not None]),
                   models=raw.get("models"))
    write_rows(out, "tracker", rows)
    write_json(out, "tracker", summary)
    if rows:
        print("tracker: %d real calls; tracker work median %.3f ms per call, model call median %.1f s -> %.5f%%"
              % (len(rows), summary["tracker_ms_per_call"]["median"], summary["model_seconds_per_call"]["median"],
                 summary["tracker_pct_of_model_time"]["median"]))
    return summary


# --------------------------------------------------------- live: savings
async def full_rerun(configs, item, stages):
    """Rerun all five agents with the clean pipeline, the way recovery would without lineage."""
    previous, calls, start = None, [], time.perf_counter()
    for name in rp.STAGES:
        s = stages[name]
        rp.check_settings(configs[name], s["model_config"], name)
        payload = dict(s["input"]) if previous is None else dict(
            original_specification=item["prompt"], previous_stage=previous[0], previous_artifact=previous[1])
        text = await rp.call_role(configs[name], name, s["guidance"], payload)
        calls.append(dict(stage=name, output=text, **rp.call_role.last))
        previous = (name, text)
    return calls, time.perf_counter() - start


def savings(args, out):
    cfg = SETTINGS[args.level]
    configs, models = load_live_configs(args)
    raw_path = out / "savings_raw.json"
    raw = raw_state(raw_path, models=models, source=rel(SOURCE))
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        warm_up(configs, loop)
        for index in live_tasks(args, cfg):
            item = rp.load_items()[index]
            if raw["tasks"].get(item["task_id"], {}).get("status") == "completed":
                continue
            stages = {s["stage"]: s for s in
                      rp.read_json(rp.source_attempt(SOURCE, item["task_id"]) / "trace.json")["stages"]}
            task_out = out / "savings" / ("task-%03d" % index)
            (task_out / "r1").mkdir(parents=True, exist_ok=True)
            print("savings: %s R1 recovery" % item["task_id"], flush=True)
            start = time.perf_counter()
            trace = loop.run_until_complete(rp.recover_task(recovery_args(), configs, item, task_out / "r1"))
            r1_wall = time.perf_counter() - start
            print("savings: %s full five-agent rerun" % item["task_id"], flush=True)
            calls, full_wall = loop.run_until_complete(full_rerun(configs, item, stages))
            m = trace["metrics"]
            raw["tasks"][item["task_id"]] = dict(
                status="completed", index=index,
                r1=dict(calls=m["llm_calls"], tokens=m["prompt_tokens"] + m["completion_tokens"],
                        model_seconds=m["model_seconds"], wall_seconds=round(r1_wall, 3),
                        final_code=(task_out / "r1" / "final.py").read_text(encoding="utf-8")),
                full=dict(calls=len(calls), tokens=sum(c["prompt_tokens"] + c["completion_tokens"] for c in calls),
                          model_seconds=round(sum(c["elapsed_seconds"] for c in calls), 3),
                          wall_seconds=round(full_wall, 3),
                          final_code=rp.unwrap_code(norm(calls[-1]["output"])), stages=calls))
            rp.save(raw_path, raw)
    finally:
        loop.close()
    return analyse_savings(out, raw)


def analyse_savings(out, raw, grades=None):
    rows = []
    for task_id, t in raw["tasks"].items():
        row = dict(task_id=task_id)
        for side in ("full", "r1"):
            for k in ("calls", "tokens", "model_seconds", "wall_seconds"):
                row["%s_%s" % (side, k)] = t[side][k]
            if grades is not None:
                row[side + "_final_passes"] = grades[(t["index"], rp.h(t[side]["final_code"]))]
        rows.append(row)
    summary = dict(tasks=len(rows), models=raw.get("models"))
    for k in ("calls", "tokens", "model_seconds", "wall_seconds"):
        full, r1 = sum(r["full_" + k] for r in rows), sum(r["r1_" + k] for r in rows)
        summary[k] = dict(full_rerun=round(full, 3), r1=round(r1, 3),
                          saved_pct=round(100 * (1 - r1 / full), 2) if full else None)
    if grades is not None:
        for side in ("full", "r1"):
            summary[side + "_final_passes"] = sum(bool(r[side + "_final_passes"]) for r in rows)
    write_rows(out, "savings", rows)
    write_json(out, "savings", summary)
    plt = pyplot()
    if plt and rows:
        fig, axes = plt.subplots(1, 4, figsize=(11, 3.2))
        for ax, k in zip(axes, ("calls", "tokens", "model_seconds", "wall_seconds")):
            ax.bar(["full rerun", "R1"], [summary[k]["full_rerun"], summary[k]["r1"]])
            ax.set_title(k.replace("_", " "))
        fig.suptitle("Live real runs, %d tasks" % len(rows))
        fig.tight_layout()
        fig.savefig(out / "savings.png", dpi=150)
        plt.close(fig)
    if rows:
        print("savings: %d tasks; R1 saves %s%% of calls, %s%% of tokens, %s%% of model time, %s%% of wall time%s"
              % (len(rows), summary["calls"]["saved_pct"], summary["tokens"]["saved_pct"],
                 summary["model_seconds"]["saved_pct"], summary["wall_seconds"]["saved_pct"],
                 "; final code passes: full rerun %d, R1 %d" % (summary["full_final_passes"], summary["r1_final_passes"])
                 if grades is not None else ""))
    return summary


# ----------------------------------------------------- live: determinism
def code_shape(text):
    """The code with docstrings removed and formatting ignored, or None if it does not parse."""
    try:
        tree = ast.parse(rp.unwrap_code(norm(text)))
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and body
                and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant)
                and isinstance(body[0].value.value, str)):
            node.body = body[1:] or [ast.Pass()]
    return ast.dump(tree)


def determinism(args, out):
    cfg = SETTINGS[args.level]
    tasks = live_tasks(args, cfg, "det_tasks")
    repeats = args.repeats or cfg["det_repeats"]
    study = rp.read_json(R1_RUN / "study.json")
    configs, models = load_live_configs(args)
    raw_path = out / "determinism_raw.json"
    raw = rp.read_json(raw_path) if raw_path.is_file() else dict(r1_run=rel(R1_RUN), calls=[], models=models)
    done = {(c["task_id"], c["stage"], c["repeat"]) for c in raw["calls"]}
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        warm_up(configs, loop)
        for index in tasks:
            task_id = "HumanEval/%d" % index
            trace = rp.read_json(R1_RUN / study["tasks"][task_id]["folder"] / "trace.json")
            source = {s["stage"]: s for s in rp.read_json(ROOT / trace["source_trace"])["stages"]}
            for stage in RERUN:
                saved = [s for s in trace["stages"] if s["stage"] == stage][0]
                rp.check_settings(configs[stage], source[stage]["model_config"], stage)
                for r in range(repeats):
                    if (task_id, stage, r) in done:
                        continue
                    print("determinism: %s %s repeat %d/%d" % (task_id, stage, r + 1, repeats), flush=True)
                    text = loop.run_until_complete(rp.call_role(configs[stage], stage, saved["guidance"],
                                                                saved["input"]))
                    raw["calls"].append(dict(task_id=task_id, index=index, stage=stage, repeat=r, output=text,
                                             saved_output=saved["delivered_output"], **rp.call_role.last))
                    rp.save(raw_path, raw)
    finally:
        loop.close()
    return analyse_determinism(out, raw)


def analyse_determinism(out, raw, grades=None):
    groups = {}
    for c in raw["calls"]:
        groups.setdefault((c["task_id"], c["stage"]), []).append(c)
    rows = []
    for (task_id, stage), calls in sorted(groups.items()):
        calls.sort(key=lambda c: c["repeat"])
        first = calls[0]["output"]
        shape = code_shape(first)
        others = max(1, len(calls) - 1)
        row = dict(task_id=task_id, stage=stage, repeats=len(calls),
                   distinct_outputs=len({c["output"] for c in calls}),
                   same_text_as_first=round(sum(c["output"] == first for c in calls[1:]) / others, 4),
                   same_code_as_first=round(sum(shape is not None and code_shape(c["output"]) == shape
                                                for c in calls[1:]) / others, 4),
                   same_text_as_saved_run=round(sum(c["output"] == c["saved_output"] for c in calls) / len(calls), 4),
                   median_seconds=round(statistics.median(c["elapsed_seconds"] for c in calls), 3))
        if grades is not None:
            results = [grades[(c["index"], rp.h(rp.unwrap_code(norm(c["output"]))))] for c in calls]
            row.update(pass_rate=round(sum(bool(x) for x in results) / len(results), 4),
                       same_pass_fail=len(set(results)) == 1)
        rows.append(row)
    summary = {}
    for stage in RERUN:
        sel = [r for r in rows if r["stage"] == stage]
        if not sel:
            continue
        summary[stage] = dict(tasks=len(sel), **{k: round(statistics.mean(r[k] for r in sel), 4) for k in
                                                ("same_text_as_first", "same_code_as_first", "same_text_as_saved_run")})
        if grades is not None:
            summary[stage]["tasks_with_same_pass_fail"] = round(statistics.mean(r["same_pass_fail"] for r in sel), 4)
    write_rows(out, "determinism", rows)
    write_json(out, "determinism", dict(by_task=rows, by_stage=summary, models=raw.get("models"),
                                        graded=grades is not None))
    plt = pyplot()
    if plt and summary:
        keys = ["same_text_as_first", "same_code_as_first", "same_text_as_saved_run"] + (
            ["tasks_with_same_pass_fail"] if grades is not None else [])
        fig, ax = plt.subplots(figsize=(7, 4))
        for i, stage in enumerate(summary):
            ax.bar([k + i * 0.4 for k in range(len(keys))], [summary[stage][k] * 100 for k in keys], width=0.4,
                   label=stage)
        ax.set_xticks([k + 0.2 for k in range(len(keys))])
        ax.set_xticklabels([k.replace("_", " ") for k in keys], rotation=20, ha="right", fontsize=8)
        ax.set_ylabel("%")
        ax.set_ylim(0, 105)
        ax.set_title("Repeating identical real calls at temperature 0")
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / "determinism.png", dpi=150)
        plt.close(fig)
    for stage, s in summary.items():
        print("determinism: %-13s same text %.0f%%, same code %.0f%%, same as saved run %.0f%%%s"
              % (stage, s["same_text_as_first"] * 100, s["same_code_as_first"] * 100,
                 s["same_text_as_saved_run"] * 100,
                 ", same pass/fail %.0f%%" % (s["tasks_with_same_pass_fail"] * 100) if grades is not None else ""))
    return summary


# --------------------------------------------------------------- grading
def grade(args):
    """Grade the final code of savings and the outputs of determinism with the project's Docker tests."""
    from check_suites import evaluate_artifact, load_suite
    out = args.folder.resolve()
    subprocess.run(["docker", "info"], check=True, stdout=subprocess.DEVNULL)
    image = subprocess.check_output(["docker", "image", "inspect", args.image, "--format", "{{.Id}}"],
                                    text=True).strip()
    items = rp.load_items()
    cache_path = out / "grades.json"
    saved = rp.read_json(cache_path) if cache_path.is_file() else {}
    # Legacy code-only grades have no task/test/image provenance and are regraded.
    cache = saved.get("results", {}) if saved.get("schema_version") == "micro-grades/v2" else {}
    grades = {}
    evaluator_hashes = {name: sha(ROOT / name) for name in
                       ("check_suites.py", "evaluate_humaneval.py", "recover_pm.py")}
    work = []
    if (out / "savings_raw.json").is_file():
        savings_raw = rp.read_json(out / "savings_raw.json")
        work += [(t["index"], t[side]["final_code"], "%s savings %s" % (tid, side))
                 for tid, t in savings_raw["tasks"].items() for side in ("full", "r1")]
    if (out / "determinism_raw.json").is_file():
        det_raw = rp.read_json(out / "determinism_raw.json")
        work += [(c["index"], rp.unwrap_code(norm(c["output"])), "%s %s repeat %d" % (c["task_id"], c["stage"],
                                                                                      c["repeat"]))
                 for c in det_raw["calls"]]
    if not work:
        raise SystemExit("Nothing to grade in %s: run savings or determinism first." % out)
    for index, code, label in work:
        key = grade_key(items[index]["task_id"], code, image, sha(ROOT / "data/HumanEval.jsonl"),
                        sha(ROOT / ("tests/HumanEval_%d.json" % index)), evaluator_hashes)
        if key not in cache:
            result = evaluate_artifact(code, items[index], load_suite(index), image)
            if any(c["status"] not in ("passed", "failed") for c in result["checks"]):
                raise RuntimeError("Grading unresolved; no pass/fail result was cached.")
            cache[key] = rp.passes(result)
            print("grade: %s -> %s" % (label, "pass" if cache[key] else "fail"), flush=True)
            rp.save(cache_path, dict(schema_version="micro-grades/v2", results=cache))
        grades[(index, rp.h(code))] = cache[key]
    if (out / "savings_raw.json").is_file():
        analyse_savings(out, savings_raw, grades)
    if (out / "determinism_raw.json").is_file():
        analyse_determinism(out, det_raw, grades)


# ---------------------------------------------------------------- main
def main():
    global SOURCE, R1_RUN
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in OFFLINE + LIVE + ["offline", "live"]:
        sub = commands.add_parser(name)
        sub.add_argument("--quick", action="store_true", help="Small settings to check everything works.")
        sub.add_argument("--output", type=Path, help="Results folder (default runs/benchmarks/micro-<time>).")
        sub.add_argument("--source", type=Path, default=SOURCE, help="PM-injection replay study (real runs).")
        sub.add_argument("--r1-run", type=Path, default=R1_RUN, help="R1 drop recovery run (real runs).")
        if name in ("detection", "offline"):
            sub.add_argument("--recovery-runs", default=",".join(RECOVERY_RUNS),
                             help="Comma-separated recovery runs whose rerun inputs are scanned.")
        if name in LIVE + ["live"]:
            sub.add_argument("--config", type=Path, default=ROOT / "config/config2.yaml")
            sub.add_argument("--tasks", help="Comma-separated HumanEval indices (default: 20 spread over the set).")
            sub.add_argument("--repeats", type=int, help="determinism: calls per task and role (quick 2, full 5).")
    graded = commands.add_parser("grade")
    graded.add_argument("folder", type=Path, help="Folder holding savings_raw.json and/or determinism_raw.json.")
    graded.add_argument("--image", default="python:3.11-slim")
    args = parser.parse_args()

    if args.command == "grade":
        grade(args)
        return
    args.level = "quick" if args.quick else "full"
    SOURCE, R1_RUN = args.source.resolve(), args.r1_run.resolve()
    for path, flag in ((SOURCE, "--source"), (R1_RUN, "--r1-run")):
        if not (path / "study.json").is_file():
            parser.error("%s %s has no study.json" % (flag, path))
    out = (args.output or ROOT / "runs/benchmarks" / ("micro-" + datetime.now(timezone.utc)
                                                       .strftime("%Y%m%dT%H%M%S%fZ"))).resolve()
    out.mkdir(parents=True, exist_ok=True)
    args.output = out
    meta_path = out / "machine.json"
    meta = rp.read_json(meta_path) if meta_path.is_file() else dict(machine=machine_info(), runs=[])
    meta["runs"].append(dict(command=args.command, level=args.level, source=rel(SOURCE), r1_run=rel(R1_RUN),
                             started=datetime.now(timezone.utc).isoformat(timespec="seconds")))
    write_json(out, "machine", meta)
    print("MICROBENCHMARKS (%s): %s" % (args.level, out), flush=True)
    if pyplot() is None:
        print("matplotlib is not installed: writing CSV and JSON only (pip install matplotlib for plots).")
    benchmarks = dict(lineage=lineage_bench, detection=detection, cost=cost, tracker=tracker, savings=savings,
                      determinism=determinism)
    names = OFFLINE if args.command == "offline" else LIVE if args.command == "live" else [args.command]
    for name in names:
        started = time.perf_counter()
        benchmarks[name](args, out)
        print("%s finished in %.1f s" % (name, time.perf_counter() - started), flush=True)
    print("Results:", out)


if __name__ == "__main__":
    main()
