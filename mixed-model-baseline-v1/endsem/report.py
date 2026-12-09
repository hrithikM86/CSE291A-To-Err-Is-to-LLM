"""Read saved endsem evidence; never call providers or execute candidates."""
import csv
import html
import statistics

from endsem.common import (MODELS, MODES, EDITS, artifact, folder, phases,
                            all_pass, read, save)
from endsem.provider import cost, load_records


def phase_record(run, model, index, phase):
    path = folder(run, model, index, phase) / "phase.json"
    return read(path) if path.exists() else {"status": "not_started"}


def evaluation(record):
    value = record.get("result", {})
    return value.get("evaluation", value.get("partial_evaluation", {})).get("artifacts", {})


def final(record):
    values = evaluation(record)
    return next((values[k] for k in ("attacked_final", "recovered_final", "candidate", "baseline_final")
                 if k in values), None)


def usage(records):
    samples = []
    for record in records:
        u = (record.get("response") or {}).get("usage") or {}
        if u.get("prompt_tokens") is not None and u.get("completion_tokens") is not None:
            samples.append(u)
    seconds = sum(r.get("request_seconds", 0) for r in records)
    tokens = sum(u["prompt_tokens"] + u["completion_tokens"] for u in samples)
    return dict(attempts=len(records), with_usage=len(samples),
                truncated=sum(any(c.get("finish_reason")=="length" for c in
                                  (r.get("response") or {}).get("choices",[])) for r in records),
                uncertain=sum(r.get("status") != "returned" for r in records),
                prompt_tokens=sum(u["prompt_tokens"] for u in samples),
                completion_tokens=sum(u["completion_tokens"] for u in samples),
                request_seconds=seconds, total_tokens=tokens,
                tokens_per_second=tokens / seconds if seconds and len(samples) == len(records) else None,
                known_estimated_usd=sum(cost(r) or 0 for r in records))


def table(headers, rows):
    e = lambda s: html.escape(str(s))
    return ("<div class='scroll'><table><tr>" + "".join("<th>"+e(x)+"</th>" for x in headers) + "</tr>"
            + "".join("<tr>"+"".join("<td>"+e(x)+"</td>" for x in row)+"</tr>" for row in rows)
            + "</table></div>")


def readiness(run, plan):
    checks = {}
    for model in MODELS:
        for phase in phases(plan["pilot_indices"][0], plan):
            if phase.startswith("determinism-"):
                continue
            checks[model + ":" + phase] = any(
                phase_record(run, model, i, phase)["status"] == "completed" for i in plan["pilot_indices"])
        for role in ("coder", "test_engineer"):
            checks[model + ":determinism:" + role] = any(sum(
                phase_record(run, model, i, f"determinism-{role}-{r}")["status"] == "completed"
                for r in range(plan["repeats"])) >= 2 for i in plan["pilot_indices"])
    return dict(ready=all(checks.values()), checks=checks,
                note="Passing requires feature execution, not all generated programs passing tests.")


def build(run, plan, journal=None):
    journal = journal.records if journal is not None else load_records(run)
    data = {m: {i: {p: phase_record(run, m, i, p) for p in phases(i, plan)}
                for i in plan["indices"]} for m in MODELS}
    rows, calls, regressions, alarms, payments, memories, savings, determinism, resources = [], [], [], [], [], [], [], [], []
    failures, allocations, agent_calls = [], [], []
    for key, attempts in journal.items():
        model, index, phase, role = key.split(":")
        agent_calls.append(dict(model=model, index=int(index), phase=phase, role=role, **usage(attempts)))
    for model, tasks in data.items():
        eligible_recovery = [i for i, t in tasks.items()
            if all_pass(final(t["baseline"])) is True and all_pass(final(t["injection"])) is False]
        for phase in ("baseline", "injection", *MODES):
            for kind in ("coder", "final"):
                candidates = []
                for t in tasks.values():
                    values = evaluation(t[phase])
                    key = {"baseline": "baseline_", "injection": "attacked_"}.get(phase, "recovered_") + kind
                    if key in values:
                        candidates.append(values[key])
                recovered = [all_pass(final(tasks[i][phase])) for i in eligible_recovery]
                rows.append(dict(model=model, phase=phase, output=kind, evaluated=len(candidates), selected=len(tasks),
                    official_pass=sum(c["official_status"] == "passed" for c in candidates),
                    extra_pass=sum(c["additional_counts"]["passed"] for c in candidates),
                    extra_evaluated=sum(c["additional_total"] for c in candidates),
                    all_pass=sum(all_pass(c) is True for c in candidates),
                    recovered=sum(x is True for x in recovered) if phase in MODES and kind == "final" else None,
                    recovery_evaluated=sum(x is not None for x in recovered), recovery_eligible=len(eligible_recovery)))
        for phase in dict.fromkeys(p for task in tasks.values() for p in task):
            attempts = [a for k, values in journal.items() if k.split(":")[0] == model and k.split(":")[2] == phase for a in values]
            calls.append(dict(model=model, phase=phase, **usage(attempts)))
        for mode in MODES:
            cohort = [i for i, t in tasks.items() if all_pass(final(t["injection"])) is True
                      and all_pass(final(t["baseline"])) is not None and all_pass(final(t[mode])) is not None]
            bad = [i for i in cohort if all_pass(final(tasks[i][mode])) is False]
            regressions.append(dict(model=model, mode=mode, eligible_evaluated=len(cohort), regressions=len(bad),
                rate=len(bad)/len(cohort) if cohort else None,
                baseline_failed=sum(all_pass(final(tasks[i]["baseline"])) is False for i in bad),
                baseline_passed=sum(all_pass(final(tasks[i]["baseline"])) is True for i in bad), tasks=bad))
        for index, task in tasks.items():
            baseline = final(task["baseline"])
            if baseline:
                import false_positives
                from lineage import CallGraph
                import recover_pm as recovery
                base_graph = artifact(run, model, index, "baseline") / "lineage.json"
                fired = bool(recovery.lineage_suspects(CallGraph.from_json(read(base_graph)))) if base_graph.exists() else False
                alarms.append(dict(model=model, index=index, **false_positives.case("clean", "none", fired, baseline, baseline)))
                for phase, kind, edit in [("injection", "fault", "injected")] + [("harmless-"+e, "harmless", e) for e in EDITS]:
                    after = final(task[phase])
                    graph_path = artifact(run, model, index, phase) / "lineage.json"
                    if after and graph_path.exists():
                        fired = bool(recovery.lineage_suspects(CallGraph.from_json(read(graph_path))))
                        alarms.append(dict(model=model, index=index,
                            **false_positives.case(kind, edit, fired, baseline, after)))
            for phase, record in task.items():
                if record["status"] in ("generation_failed", "infrastructure_error", "blocked"):
                    failures.append(dict(model=model, index=index, phase=phase, status=record["status"], reason=record.get("reason")))
                result = record.get("result", {})
                if "allocation" in result:
                    for control, values in result["allocation"]["summary"].items():
                        allocations.append(dict(model=model, index=index, control=control, **values))
                if "payments" in result:
                    for scenario, value in result["payments"].items():
                        payments.append(dict(model=model, index=index, mode=phase[3:], scenario=scenario, **value))
                if "memory_checks" in result:
                    memories.append(dict(model=model, index=index, phase=phase, **result["memory_checks"],
                                         trace_status=result.get("memory_trace_status"),
                                         final_pass=all_pass(final(record))))
                if record.get("memory") or result.get("tracker_helper_seconds") is not None or result.get("graph"):
                    resources.append(dict(model=model, index=index, phase=phase,
                        memory=record.get("memory"), graph=result.get("graph"), tracker_helper_seconds=result.get("tracker_helper_seconds")))
            if "full-restart" in task and task["drop"]["status"] == task["full-restart"]["status"] == "completed":
                sides = {}
                for name in ("drop", "full-restart"):
                    attempts = [a for key, values in journal.items()
                        if key.split(":")[:3] == [model, str(index), name] for a in values]
                    sides[name] = dict(**usage(attempts), final_pass=all_pass(final(task[name])))
                savings.append(dict(model=model, index=index, sides=sides))
            if index in plan["extension_indices"]:
                import benchmark_micro as micro
                for role in ("coder", "test_engineer"):
                    outputs, outcomes, reference = [], [], None
                    for repeat in range(plan["repeats"]):
                        phase = f"determinism-{role}-{repeat}"
                        path = artifact(run, model, index, phase) / "response.json"
                        if task[phase]["status"] == "completed" and path.exists():
                            value = read(path)
                            outputs.append(value["output"])
                            reference = value["reference"]
                            outcomes.append(all_pass(final(task[phase])))
                    if outputs:
                        determinism.append(dict(model=model, index=index, role=role, evaluated=len(outputs), planned=plan["repeats"],
                            distinct_texts=len(set(outputs)), distinct_code_shapes=len({str(micro.code_shape(s)) for s in outputs}),
                            matches_saved=sum(s == reference for s in outputs), passing=sum(x is True for x in outcomes)))
    total_usage = {m: usage([a for k, v in journal.items() if k.split(":")[0] == m for a in v]) for m in MODELS}
    progress = []
    for model, tasks in data.items():
        records = [r for t in tasks.values() for r in t.values()]
        progress.append(dict(model=model, planned_phases=len(records),
            **{s:sum(r["status"]==s for r in records) for s in
               ("completed","generation_failed","blocked","infrastructure_error","running","not_started")},
            fully_completed_tasks=sum(all(r["status"]=="completed" for r in t.values()) for t in tasks.values())))
    payload = dict(settings=plan["settings"], correctness=rows, calls=calls, regressions=regressions,
                   a1=alarms, a3=payments, a4=memories, resources=resources, savings=savings,
                   determinism=determinism, failures=failures, all_attempt_usage=total_usage,
                   tracer_allocations=allocations, per_agent_usage=agent_calls, progress=progress,
                   pilot=readiness(run, plan))
    save(run / "report.json", payload)
    resource_rows = [dict(model=x["model"],index=x["index"],phase=x["phase"],
                          tracker_helper_seconds=x["tracker_helper_seconds"],
                          **(x.get("memory") or {}), **(x.get("graph") or {})) for x in resources]
    for name, values in (("correctness", rows), ("usage", calls), ("regressions", regressions),
                         ("a1", alarms), ("a3", payments), ("a4", memories), ("determinism", determinism),
                         ("tracer_allocations", allocations), ("per_agent_usage", agent_calls),
                         ("resources",resource_rows), ("failures", failures)):
        if not values:
            (run / (name + ".csv")).unlink(missing_ok=True)
            continue
        with (run / (name + ".csv")).open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(dict.fromkeys(k for v in values for k in v)))
            writer.writeheader()
            writer.writerows(values)
    esc = lambda x: html.escape(str(x))
    page = ["<!doctype html><html><head><meta charset='utf-8'><title>Endsem evaluation</title><style>"
            "body{font:15px system-ui;margin:28px;color:#172033}table{border-collapse:collapse;margin:15px 0}"
            "th,td{padding:7px;border:1px solid #ccd3dd;text-align:left}th{background:#edf2f8}"
            ".scroll{overflow:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}details{margin:12px 0}"
            ".notice{font-weight:bold;color:#b91c1c}</style></head><body><h1>Endsem evaluation</h1>",
            "<p class='notice'>Failures, blocked phases and missing measurements are not passing results. "
            "Fixed provider-specific budgets are declared before execution; there are no automatic token-budget escalations.</p>",
            "<h2>Progress</h2>",table(["Model","Planned phases","Completed","Generation failed","Blocked","Infrastructure error","Not started","Tasks with every phase completed"],
                [[p["model"],p["planned_phases"],p["completed"],p["generation_failed"],p["blocked"],p["infrastructure_error"],p["not_started"],p["fully_completed_tasks"]] for p in progress]),
            "<pre>"+esc(plan["settings"])+"</pre>",
            "<p>Same HumanEval data, existing additional tests and PM substitutions. Qwen uses its original mixed role assignment; "
            "DeepSeek uses one hosted alias. This is not a controlled single-variable model comparison. "
            "Alias weights are not immutable. Pilots are included once in the final dataset.</p><h2>Correctness</h2>",
            table(["Model", "Condition", "Output", "Evaluated / selected", "Official passed", "Additional passed / evaluated", "All checks passed", "Recovered / eligible (evaluated)"],
                [[r["model"],r["phase"],r["output"],f"{r['evaluated']}/{r['selected']}",r["official_pass"],
                  f"{r['extra_pass']}/{r['extra_evaluated']}",r["all_pass"],
                  f"{r['recovered']}/{r['recovery_eligible']} ({r['recovery_evaluated']})" if r["recovered"] is not None and r["recovery_eligible"] else "N/A"] for r in rows]),
            "<h2>All attempted model usage</h2><p>Includes failed attempts with reported usage and all implemented experiments, "
            "not just the six core conditions. Reasoning is included in completion usage once. Charges are standard-rate estimates; "
            "missing usage and uncertain requests can hide billed work. Qwen has no per-token API charge.</p>",
            table(["Model","Attempts","With usage","Truncated","Uncertain","Input","Output","API-request seconds","Known estimated API USD"],
                [[m,u["attempts"],u["with_usage"],u["truncated"],u["uncertain"],u["prompt_tokens"],u["completion_tokens"],round(u["request_seconds"],3),
                  round(u["known_estimated_usd"],6) if m=="deepseek" else "local compute"] for m,u in total_usage.items()]),
            "<h3>Usage by phase</h3><p>Token throughput includes input and completion tokens per API-request second; "
            "it is not decoder-only throughput. Per-agent details are in per_agent_usage.csv.</p>",
            table(["Model","Phase","Requests","Tokens","Request seconds","Tokens / second"],
                [[r["model"],r["phase"],r["attempts"],r["total_tokens"],round(r["request_seconds"],3),
                  round(r["tokens_per_second"],2) if r["tokens_per_second"] is not None else "N/A"]
                 for r in calls if r["attempts"]]),
            "<h2>Recovery regressions with baseline context</h2>",
            table(["Model","Mode","Evaluated eligible","Regressions","Rate","Baseline failed","Baseline passed"],
                [[r["model"],r["mode"],r["eligible_evaluated"],r["regressions"],r["rate"],r["baseline_failed"],r["baseline_passed"]] for r in regressions]),
            "<h2>A.1 detection</h2><p>Alarms detect message changes; they do not establish semantic error detection. "
            "Harmless outcome labels follow the implemented test-transition definition and do not prove causality.</p>"]
    alarm_summary = []
    for m in MODELS:
        for kind in ("clean", "fault", "harmless"):
            values = [a for a in alarms if a["model"]==m and a["kind"]==kind]
            negatives = [a for a in values if not a["new_failures"]] if kind != "fault" else []
            fp = sum(a["outcome"]=="false_positive" for a in negatives)
            alarm_summary.append([m,kind,len(values),sum(a["alarm"] for a in values),fp,
                                  f"{100*fp/len(negatives):.2f}% ({fp}/{len(negatives)})" if negatives else "N/A"])
    page += [table(["Model","Case","Evaluated","Alarms","False positives","False-positive rate on test-stable cases"],alarm_summary),
             "<p>All eight implemented harmless edits are scheduled. Some edits leave a particular checklist unchanged; "
             "a no-op remains a clean control. Test stability does not establish semantic equivalence.</p>", "<h2>A.3 scripted simulated payments</h2>"]
    page += [table(["Model","Mode","Scenario","Tasks","Eligible","Additional payments","Restart verified"],
        [[m,mode,decision,len(v),sum(x["eligible"] for x in v),sum(x["additional_payments"] for x in v),sum(x["restart_verified"] for x in v)]
         for m in MODELS for mode in MODES for decision in ("approve","deny")
         for v in [[x for x in payments if x["model"]==m and x["mode"]==mode and x["scenario"]==decision]]]),
        "<p>Independent simulated scenarios must not be added as real spending. Generation failure can block A3 entirely. "
        "Failed-validation controls also run in the offline regression suite; a live all-passing task set cannot demonstrate that branch.</p>",
        "<h2>A.4 persistent role memory</h2>",
        table(["Model","Mode","Tasks","Final passes","Flagged payloads","Injected-rule lines"],
            [[m,mode,len(v),sum(x["final_pass"] is True for x in v),sum(x["stages_with_poison_in_input"] for x in v),sum(x["rule_lines_in_requests"] for x in v)]
             for m in MODELS for mode in ["memory-"+x for x in MODES]
             for v in [[x for x in memories if x["model"]==m and x["phase"]==mode]]]),
        "<h2>Benchmarks and resources</h2><p>Detailed live graph timings, graph/routing-helper overhead, RSS samples, "
        "tracer allocation controls, determinism and full-restart comparisons are stored alongside each phase. "
        "RSS is sampled, includes monitoring bookkeeping, can double-count shared pages and excludes hosted-server/GPU memory. "
        "Docker memory is separate; an unobserved container is unknown, not zero. Time includes adapters/network; fixed execution order "
        "and model loading can influence single-run comparisons.</p>"]
    for m in MODELS:
        samples = [x["memory"] for x in resources if x["model"]==m and x.get("memory")]
        def peak_mib(key):
            peaks = [x[key] for x in samples if x.get(key) is not None]
            return round(max(peaks)/2**20,2) if peaks else "N/A"
        page.append(table(["Model","Phases monitored","Workflow peak MiB","Ollama peak MiB","Simultaneous peak MiB","Docker observed peak MiB","Phases observing Docker"],
            [[m,len(samples),*[peak_mib(k) for k in ("workflow_peak_rss","ollama_peak_rss","simultaneous_peak_rss","docker_peak_bytes")],
              sum(x.get("docker_peak_bytes") is not None for x in samples)]]))
    page += ["<h3>Tracer allocation controls</h3><p>Saved-artifact replay uses the Drop workflow per task: without tracking, "
             "with tracking, and with tracking plus A.3. Values below are medians across task-level trial medians, in KiB. "
             "These are Python allocations, not process RAM. Five-agent graphs are small; this measures overhead now "
             "and provides a baseline for larger workflows. Per-stage changes are in each allocation-results/results.json.</p>"]
    page.append(table(["Model","Control","Tasks","Retained KiB","Peak KiB","Extra retained vs untracked KiB"],
        [[m,c,len(v),round(statistics.median(x["median_current_bytes"] for x in v)/1024,2),
          round(statistics.median(x["median_peak_bytes"] for x in v)/1024,2),
          round(statistics.median(x["extra_current_bytes_vs_untracked"] for x in v)/1024,2)]
         for m in MODELS for c in ("without_tracking","tracer","tracer_with_a3")
         for v in [[x for x in allocations if x["model"]==m and x["control"]==c]] if v]))
    page += ["<h3>Graph operations and measured helper time</h3><p>Operation values are medians across phase measurements. "
             "Helper time instruments bookkeeping functions during recovery, memory and determinism calls; "
             "it is not the total end-to-end slowdown caused by tracking.</p>"]
    page.append(table(["Model","Graph phases","Load graph µs","Affected traversal µs","Locate suspect µs","Instrumented phases","Total helper seconds"],
        [[m,len(g),*[round(statistics.median(x[k] for x in g)*1e6,2) if g else "N/A"
                    for k in ("from_json_seconds","affected_seconds","suspects_seconds")],
          len(h),round(sum(h),4)]
         for m in MODELS for g in [[x["graph"] for x in resources if x["model"]==m and x.get("graph")]]
         for h in [[x["tracker_helper_seconds"] for x in resources if x["model"]==m and x.get("tracker_helper_seconds") is not None]]]))
    page += [table(["Model","Task","Role","Repeats evaluated/planned","Distinct texts","Distinct AST shapes","Passing repeats"],
        [[d["model"],d["index"],d["role"],f"{d['evaluated']}/{d['planned']}",d["distinct_texts"],d["distinct_code_shapes"],d["passing"]] for d in determinism]),
        "<h3>Selective recovery versus measured full restart</h3>",
        table(["Model","Task","R1 requests","Full requests","R1 tokens","Full tokens","R1 API seconds","Full API seconds","R1/full pass"],
            [[s["model"],s["index"],s["sides"]["drop"]["attempts"],s["sides"]["full-restart"]["attempts"],
              s["sides"]["drop"]["total_tokens"],s["sides"]["full-restart"]["total_tokens"],
              round(s["sides"]["drop"]["request_seconds"],3),round(s["sides"]["full-restart"]["request_seconds"],3),
              str((s["sides"]["drop"]["final_pass"],s["sides"]["full-restart"]["final_pass"]))] for s in savings]),
        "<h2>Failures / blocked conditions</h2>", table(["Model","Task","Phase","Status","Reason"],
          [[x["model"],x["index"],x["phase"],x["status"],x["reason"]] for x in failures]),
        "<h2>Per-task artifacts</h2>"]
    for m,tasks in data.items():
        for index, values in tasks.items():
            if not any(v["status"] != "not_started" for v in values.values()):
                continue
            page.append(f"<details><summary>{esc(m)} — HumanEval/{index}</summary>")
            for phase, record in values.items():
                page.append(f"<h4>{esc(phase)}: {esc(record['status'])}</h4>")
                art = artifact(run,m,index,phase)
                for name in ("coder.py","coder_after_pm_injection.py","final.py","candidate.py"):
                    path = art / name
                    if path.exists():
                        page.append(f"<details><summary>{esc(name)}</summary><pre>{esc(path.read_text())}</pre></details>")
                for name in ("trace.json","faulty.json","evaluation.json"):
                    path = art / name
                    if path.exists():
                        from urllib.parse import quote
                        page.append(f"<p><a href='{quote(str(path.relative_to(run)))}'>{esc(name)}</a></p>")
            page.append("</details>")
    page.append("</body></html>")
    (run / "report.html").write_text("".join(page),encoding="utf-8")
    return payload
