"""Use the existing RSS monitor and microbenchmark helpers on actual phases."""
import os
import threading
import time
from datetime import datetime, timezone

from endsem.common import save


class Memory:
    def __init__(self, folder, ollama):
        self.folder, self.ollama = folder, ollama
        self.samples, self.docker, self.errors = [], [], set()
        self.stop = threading.Event()

    def __enter__(self):
        import benchmark_end_to_end_memory as monitor
        self.monitor = monitor
        self.started = time.monotonic()

        def sample():
            while not self.stop.is_set():
                own, pids = monitor.rss_total(monitor.process_tree(os.getpid()))
                server = monitor.rss_total(monitor.ollama_processes(), pids)[0] if self.ollama else None
                self.samples.append(dict(seconds=time.monotonic() - self.started,
                                         workflow_rss=own, ollama_rss=server,
                                         simultaneous_rss=own + server if server is not None else own))
                self.stop.wait(.25)

        self.sampler = threading.Thread(target=sample, daemon=True)
        self.docker_thread = threading.Thread(target=monitor.docker_monitor,
            args=(self.stop, self.docker, self.errors, .5, "humaneval-", self.started), daemon=True)
        self.sampler.start()
        self.docker_thread.start()
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.sampler.join()
        self.docker_thread.join()
        docker_values = [sum(c["memory_bytes"] for c in sample["containers"])
                         for sample in self.docker if sample["containers"]
                         and all(c["memory_bytes"] is not None for c in sample["containers"])]
        def peak(key):
            return max((s[key] for s in self.samples if s[key] is not None), default=None)
        self.summary = dict(workflow_peak_rss=peak("workflow_rss"), ollama_peak_rss=peak("ollama_rss"),
                            simultaneous_peak_rss=peak("simultaneous_rss"),
                            docker_peak_bytes=max(docker_values, default=None),
                            docker_errors=sorted(self.errors), wall_seconds=time.monotonic() - self.started,
                            note="Sampled RSS includes monitor bookkeeping; shared pages can double-count. "
                                 "Docker is separate; missing observations are not zero. Hosted server/GPU RAM is unmeasured.")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        save(self.folder / "memory" / (stamp + ".json"),
             dict(summary=self.summary, samples=self.samples, docker=self.docker))


def graph_measurements(graph):
    import benchmark_micro as micro
    import recover_pm as recovery
    from lineage import CallGraph
    data = graph.to_json()
    pm = graph.resolve("project_manager")
    return dict(nodes=len(graph.nodes), edges=sum(len(n["inputs"]) for n in graph.nodes.values()),
                model_calls=sum(n.get("kind") == "model_call" for n in graph.nodes.values()),
                affected_by_pm=len(graph.affected(pm)),
                from_json_seconds=micro.time_call(lambda: CallGraph.from_json(data), repeats=3, min_seconds=.005),
                affected_seconds=micro.time_call(lambda: graph.affected(pm), repeats=3, min_seconds=.005),
                suspects_seconds=micro.time_call(lambda: recovery.lineage_suspects(graph), repeats=3, min_seconds=.005))
