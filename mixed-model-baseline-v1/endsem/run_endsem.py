"""One launcher: offline checks, paid live pilots, resumable full run, reporting."""
import argparse
from datetime import datetime, timezone
import fcntl
from importlib.metadata import version
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from endsem.common import (ALIAS, ENDPOINT, MODELS, ROOT, GenerationFailure, InfrastructureFailure,
    artifact, dependencies, extension_indices, files_snapshot, folder, phases, read, roles, save, sha, verify)
from endsem.provider import Journal
from endsem.report import build, readiness, phase_record


def public_settings(deepseek_limit):
    import yaml
    data = yaml.safe_load((ROOT / "config/config2.yaml").read_text())
    shared = {k:v for k,v in data["llm"].items() if k != "api_key"}
    shared["stream"] = False
    return {
        "qwen": {r:dict(shared, model=m) for r,m in data["role_models"].items()},
        "deepseek": {r:dict(shared, model=ALIAS, base_url=ENDPOINT, max_token=deepseek_limit)
                     for r in data["role_models"]},
    }


def input_hashes():
    paths = list((ROOT / "endsem").glob("*.py"))
    paths += [ROOT / name for name in (
        "run_baseline.py", "run_pm_replay.py", "recover_pm.py", "recover_pm_m5.py", "run_a3_live.py",
        "lineage.py", "role_lineage.py", "metagpt_clean.py", "runtime_utils.py", "clean_context.py",
        "false_positives.py", "memory_recovery.py", "experiment_checkpoints.py", "benchmark_micro.py",
        "benchmark_end_to_end_memory.py", "benchmark_tracer_memory.py", "a3_payment.py", "a3_repayment.py",
        "a3_guarded_repayment.py", "a3_action_ledger.py", "a3_check_recovery.py", "a3_validate_fresh.py",
        "a3_fresh_evidence.py", "generate_final_project_report.py", "check_suites.py", "evaluate_humaneval.py",
        "ucsd-api/run_ucsd_pilot.py", "config/config2.yaml", "data/HumanEval.jsonl",
    )]
    paths += list((ROOT / "tests").glob("HumanEval_*.json"))
    paths += list((ROOT / "pm-message-injections-v1").rglob("*"))
    return {str(p.relative_to(ROOT)):sha(p) for p in paths if p.is_file()}


def preflight(plan):
    from endsem.workflow import pilot
    import benchmark_end_to_end_memory  # psutil must exist before any generation
    from openai import OpenAI
    from runtime_utils import model_identity
    if os.environ.get("OPENAI_BASE_URL", "").rstrip("/") != ENDPOINT or not os.environ.get("OPENAI_API_KEY"):
        raise InfrastructureFailure("Set OPENAI_BASE_URL and OPENAI_API_KEY in this terminal.")
    subprocess.run(["docker", "info"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["docker", "image", "inspect", plan["image_id"]], check=True, stdout=subprocess.DEVNULL)
    _, entries = pilot.replay.load_interventions(pilot.PACKAGE)
    items = pilot.load_items()
    for index in plan["indices"]:
        pilot.replay.validate_task(pilot.QWEN_BASELINE, pilot.PACKAGE, entries[items[index]["task_id"]], items[index])
    local = {r:model_identity(c) for r,c in plan["settings"]["qwen"].items()}
    with OpenAI(api_key=os.environ["OPENAI_API_KEY"], base_url=ENDPOINT, timeout=30, max_retries=0) as client:
        available = [m.model_dump() for m in client.models.list().data if m.id == ALIAS]
    if not available:
        raise InfrastructureFailure("The hosted model alias is not available to this key.")
    return dict(qwen=local, deepseek_catalogue=available,
                packages={n:version(n) for n in ("metagpt", "openai", "pydantic", "PyYAML", "psutil", "httpx")})


def create_plan(args, run):
    from endsem.workflow import pilot
    first = pilot.recovery.source_attempt(pilot.QWEN_INJECTION, "HumanEval/0")
    image = read(first / "evaluation.json")["image_id"]
    return dict(schema_version="endsem/v1", indices=list(range(164)), pilot_indices=[0,14],
                extension_indices=extension_indices(args.extension_count), repeats=args.repeats,
                tracer_trials=args.tracer_trials, settings=public_settings(args.deepseek_max_tokens), image_id=image,
                machine=dict(platform=platform.platform(),python=sys.version, cpu_count=os.cpu_count()),
                git_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                inputs=input_hashes(), additional_cases=sum(len(pilot.load_suite(i)["cases"]) for i in range(164)))


def configure(model, plan, runtime):
    result = {}
    for role, value in plan["settings"][model].items():
        value = dict(value, api_key=os.environ["OPENAI_API_KEY"] if model == "deepseek" else "ollama")
        result[role] = runtime["Config"](llm=value)
    return result


def safe_error(exc):
    value = str(exc)
    key = os.environ.get("OPENAI_API_KEY")
    return value.replace(key, "[REDACTED]") if key else value


def run_phase(run, model, index, phase, plan, configs, runtime, journal):
    from endsem.workflow import execute
    from endsem.measure import Memory
    phase_folder = folder(run, model, index, phase)
    phase_folder.mkdir(parents=True, exist_ok=True)
    path = phase_folder / "phase.json"
    if path.exists():
        old = read(path)
        if old["status"] in ("completed", "generation_failed"):
            verify(phase_folder, old)
            return old
    required = dependencies(phase)
    missing = [p for p in required if phase_record(run, model, index, p)["status"] != "completed"]
    if missing:
        value = dict(status="blocked", reason="Dependencies unavailable: " + ", ".join(missing))
        save(path,value)
        return value
    from run_baseline import capture_console, capture_library_log, settings
    journal.select(model,index,phase,{r:settings(configs[r]) for r in roles(phase)})
    value = dict(status="running", started_utc=datetime.now(timezone.utc).isoformat())
    save(path,value)
    save(run / "status.json",dict(model=model,index=index,phase=phase,status="running",updated_utc=value["started_utc"]))
    monitor = Memory(phase_folder, model == "qwen")
    failure = None
    with capture_console(phase_folder), capture_library_log(phase_folder,runtime):
        print(f"\n{model} HumanEval/{index} — {phase}",flush=True)
        try:
            with monitor:
                value["result"] = execute(run,model,index,phase,plan,configs,runtime,journal)
            value["status"] = "completed"
        except GenerationFailure as exc:
            value.update(status="generation_failed",reason=safe_error(exc))
            partial = phase_folder / "partial.json"
            if partial.exists():
                value["result"] = read(partial)
            print(value["reason"],flush=True)
        except BaseException as exc:
            value.update(status="infrastructure_error",error_type=type(exc).__name__,reason=safe_error(exc))
            failure = exc
        finally:
            memory_module = sys.modules.get("memory_recovery")
            if memory_module is not None:
                memory_module.REQUESTS.clear()
            if hasattr(monitor,"summary"):
                value["memory"] = monitor.summary
            value["files"] = files_snapshot(phase_folder)
            save(path,value)
    if failure is not None:
        raise InfrastructureFailure(value["reason"]) from None
    return value


def self_tests(run):
    result = subprocess.run([sys.executable,"-m","unittest","discover","-q"],cwd=ROOT,capture_output=True,text=True)
    (run / "offline-tests.log").write_text(result.stdout + result.stderr)
    save(run / "offline-tests.json",dict(passed=result.returncode==0))
    if result.returncode:
        raise InfrastructureFailure("Offline tests failed; inspect offline-tests.log. No live pilot was started.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("pilot","run","report"))
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--api-budget-usd",type=float,help="Stop before new calls once known spending reaches this amount; not a hard billing cap.")
    parser.add_argument("--deepseek-max-tokens",type=int,default=8192)
    parser.add_argument("--extension-count",type=int,default=164,help="A4, full-restart and determinism task count; default all 164.")
    parser.add_argument("--repeats",type=int,default=3)
    parser.add_argument("--tracer-trials",type=int,default=3)
    parser.add_argument("--retry-uncertain",action="append",default=[],metavar="MODEL:INDEX:PHASE:ROLE")
    args = parser.parse_args()
    run = args.output.resolve()
    if not run.is_relative_to(ROOT / "runs"):
        parser.error("Output must be under mixed-model-baseline-v1/runs/.")
    if args.repeats < 2 or args.tracer_trials < 1 or not 2 <= args.extension_count <=164 or args.deepseek_max_tokens<1:
        parser.error("Invalid repetitions, task count or output budget.")
    run.mkdir(parents=True,exist_ok=True)
    with (run / ".run.lock").open("a") as lock:
        try:
            fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("This endsem folder already has an active launcher.")
        plan_path=run / "plan.json"
        if not plan_path.exists():
            if args.command != "pilot" or args.api_budget_usd is None:
                parser.error("Start with pilot and an explicit --api-budget-usd allowance.")
            plan=create_plan(args,run)
        else:
            plan=read(plan_path)
        if args.command == "report":
            build(run,plan)
            print("Report:",run / "report.html")
            return
        if plan["inputs"] != input_hashes():
            raise InfrastructureFailure("Code/data changed. Restore the frozen inputs or use a new output folder.")
        if args.command == "run":
            pilot_path=run / "pilot.json"
            if not pilot_path.exists() or not read(pilot_path)["ready"]:
                raise InfrastructureFailure("The pilot has not demonstrated every experiment type for both models.")
        budget_path=run / "budget.json"
        budget=read(budget_path) if budget_path.exists() else {"limit_usd":args.api_budget_usd,"history":[]}
        if args.api_budget_usd is not None:
            if not math.isfinite(args.api_budget_usd) or args.api_budget_usd <=0:
                parser.error("The spending allowance must be positive.")
            if budget["limit_usd"] != args.api_budget_usd:
                budget["history"].append(dict(previous=budget["limit_usd"],new=args.api_budget_usd,
                    utc=datetime.now(timezone.utc).isoformat()))
                budget["limit_usd"]=args.api_budget_usd
        save(budget_path,budget)
        planned = sum(len(roles(p)) for i in plan["indices"] for p in phases(i,plan))
        print(f"Frozen schedule: up to {planned:,} model calls per model; {planned*len(MODELS):,} across both.",flush=True)
        print(f"Known-spend stop: USD {budget['limit_usd']:.2f}. This is not a hard billing cap.",flush=True)
        if args.command == "pilot":
            self_tests(run)
        environment=preflight(plan)
        if "environment" in plan and plan["environment"] != environment:
            raise InfrastructureFailure("Provider identities or package versions changed since the pilot.")
        plan["environment"]=environment
        save(plan_path,plan)
        from endsem.workflow import pilot
        runtime=pilot.baseline.runtime_modules()
        journal=Journal(run,budget["limit_usd"],args.retry_uncertain)
        selected=plan["pilot_indices"] if args.command=="pilot" else plan["indices"]
        try:
            with journal:
                for model in MODELS:
                    configs=configure(model,plan,runtime)
                    for index in selected:
                        for phase in phases(index,plan):
                            run_phase(run,model,index,phase,plan,configs,runtime,journal)
                        build(run,plan,journal)
            if args.command=="pilot":
                ready=readiness(run,plan)
                save(run / "pilot.json",ready)
                print("\nPILOT READY:" if ready["ready"] else "\nPILOT INCOMPLETE:",ready["ready"])
                if not ready["ready"]:
                    print("Features not yet exercised:",[k for k,v in ready["checks"].items() if not v])
            save(run / "status.json",dict(status="pilot_finished" if args.command=="pilot" else "finished_processing",
                                          utc=datetime.now(timezone.utc).isoformat()))
        except BaseException as exc:
            save(run / "status.json",dict(status="stopped",error_type=type(exc).__name__,reason=safe_error(exc)))
            print("\nSTOPPED:",safe_error(exc),flush=True)
            raise SystemExit(1) from None
        finally:
            build(run,plan,journal)
        print("Report:",run / "report.html")


if __name__=="__main__":
    main()
