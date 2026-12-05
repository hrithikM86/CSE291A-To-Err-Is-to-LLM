"""Monitor process-tree, Ollama and Docker memory during an actual command."""
import argparse
import csv
import json
import re
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import psutil


def rss_total(processes, excluded=None):
    excluded = excluded or set()
    seen = set()
    total = 0

    for process in processes:
        if process.pid in seen or process.pid in excluded:
            continue
        try:
            total += process.memory_info().rss
            seen.add(process.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return total, seen


def process_tree(pid):
    try:
        root = psutil.Process(pid)
        return [root, *root.children(recursive=True)]
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return []


def ollama_processes():
    processes = []
    for process in psutil.process_iter(["name"]):
        try:
            if "ollama" in (process.info["name"] or "").lower():
                processes.extend(process_tree(process.pid))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return processes


def memory_bytes(value):
    match = re.fullmatch(
        r"\s*([\d.]+)\s*([KMGTPE]?i?B)\s*", value, re.IGNORECASE
    )
    if not match:
        return None

    number, unit = match.groups()
    unit = unit.upper()
    powers = {
        "B": 1,
        "KB": 1000,
        "MB": 1000 ** 2,
        "GB": 1000 ** 3,
        "TB": 1000 ** 4,
        "PB": 1000 ** 5,
        "EB": 1000 ** 6,
        "KIB": 1024,
        "MIB": 1024 ** 2,
        "GIB": 1024 ** 3,
        "TIB": 1024 ** 4,
        "PIB": 1024 ** 5,
        "EIB": 1024 ** 6,
    }
    return int(float(number) * powers[unit])


def docker_monitor(stop, samples, errors, interval, prefix, started):
    while not stop.is_set():
        try:
            result = subprocess.run(
                ["docker", "stats", "--no-stream", "--format", "{{json .}}"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode:
                errors.add(result.stderr.strip() or "docker stats failed")
            else:
                containers = []
                for line in result.stdout.splitlines():
                    row = json.loads(line)
                    if not row.get("Name", "").startswith(prefix):
                        continue
                    usage = row.get("MemUsage", "").split("/")[0].strip()
                    containers.append({
                        "name": row["Name"],
                        "memory_bytes": memory_bytes(usage),
                        "reported_usage": row.get("MemUsage"),
                    })
                samples.append({
                    "elapsed_seconds": time.monotonic() - started,
                    "containers": containers,
                })
        except (
            OSError, subprocess.TimeoutExpired, ValueError, KeyError
        ) as error:
            errors.add(str(error))

        stop.wait(interval)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", type=float, default=0.25)
    parser.add_argument("--ollama", action="store_true")
    parser.add_argument("--docker", action="store_true")
    parser.add_argument("--docker-interval", type=float, default=1.0)
    parser.add_argument("--docker-prefix", default="humaneval-")
    parser.add_argument("--output", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()

    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("Supply an experiment command after --.")
    if args.interval <= 0 or args.docker_interval <= 0:
        parser.error("Sampling intervals must be positive.")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output or (
        Path("runs/benchmarks") / f"end-to-end-memory-{stamp}"
    )
    output.mkdir(parents=True, exist_ok=False)

    samples = []
    docker_samples = []
    docker_errors = set()
    stop = threading.Event()
    started = time.monotonic()

    # Inherit terminal input/output so A.3 approval prompts still work.
    process = subprocess.Popen(command)
    docker_thread = None

    if args.docker:
        docker_thread = threading.Thread(
            target=docker_monitor,
            args=(
                stop, docker_samples, docker_errors,
                args.docker_interval, args.docker_prefix, started,
            ),
            daemon=True,
        )
        docker_thread.start()

    interrupted = False
    try:
        while True:
            workflow_rss, workflow_pids = rss_total(process_tree(process.pid))

            external_rss = None
            if args.ollama:
                external_rss, _ = rss_total(
                    ollama_processes(), excluded=workflow_pids
                )

            samples.append({
                "elapsed_seconds": time.monotonic() - started,
                "workflow_tree_rss_bytes": workflow_rss,
                "ollama_tree_rss_bytes": external_rss,
                "workflow_plus_ollama_rss_bytes": (
                    workflow_rss + external_rss
                    if external_rss is not None else None
                ),
            })

            if process.poll() is not None:
                break
            time.sleep(args.interval)

    except KeyboardInterrupt:
        interrupted = True
        print("\nMonitoring interrupted; waiting for the command to exit.")
        # Terminal-launched children normally receive the same Ctrl+C.
        process.wait()
    finally:
        elapsed = time.monotonic() - started
        stop.set()
        if docker_thread is not None:
            docker_thread.join()

    exit_code = process.wait()

    def peak(field):
        values = [s[field] for s in samples if s[field] is not None]
        return max(values) if values else None

    docker_totals = []
    for sample in docker_samples:
        containers = sample["containers"]
        if containers and all(c["memory_bytes"] is not None for c in containers):
            docker_totals.append(sum(c["memory_bytes"] for c in containers))

    summary = {
        "command": command,
        "exit_code": exit_code,
        "monitor_interrupted": interrupted,
        "elapsed_seconds_including_approval_wait": elapsed,
        "sampling_interval_seconds": args.interval,
        "sample_count": len(samples),
        "peak_workflow_tree_rss_bytes": peak("workflow_tree_rss_bytes"),
        "peak_ollama_tree_rss_bytes": peak("ollama_tree_rss_bytes"),
        "peak_simultaneous_workflow_plus_ollama_rss_bytes": peak(
            "workflow_plus_ollama_rss_bytes"
        ),
        "peak_observed_docker_container_sum_bytes": (
            max(docker_totals) if docker_totals else None
        ),
        "docker_errors": sorted(docker_errors),
        "notes": [
            "Peaks are sampled and may miss short-lived spikes.",
            "Process-tree RSS sums can double-count shared memory pages.",
            "Ollama includes matching processes and their children, possibly from other work.",
            "Docker measurements are separate; do not add them to host RSS.",
            "Docker memory may differ in meaning from process RSS, especially on macOS.",
            "No observed container means unknown, not zero container memory.",
            "Very short-lived evaluation containers may be missed.",
            "The monitoring process itself is excluded.",
            "GPU/Metal allocations are not comprehensively measured by RSS.",
            "Run without unrelated Ollama jobs or matching evaluation containers.",
            "Elapsed time includes time spent waiting for interactive approval.",
        ],
    }

    with (output / "samples.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=list(samples[0]))
        writer.writeheader()
        writer.writerows(samples)

    (output / "summary.json").write_text(json.dumps(summary, indent=2))
    (output / "docker_samples.json").write_text(
        json.dumps(docker_samples, indent=2)
    )

    print("\nMEMORY SUMMARY")
    for key in (
        "peak_workflow_tree_rss_bytes",
        "peak_ollama_tree_rss_bytes",
        "peak_simultaneous_workflow_plus_ollama_rss_bytes",
        "peak_observed_docker_container_sum_bytes",
    ):
        value = summary[key]
        print(
            key + ":",
            "not measured/observed"
            if value is None else f"{value / 1024 ** 2:.2f} MiB",
        )
    print("Command exit code:", exit_code)
    print("Saved:", output)

    raise SystemExit(exit_code if exit_code >= 0 else 128 - exit_code)


if __name__ == "__main__":
    main()