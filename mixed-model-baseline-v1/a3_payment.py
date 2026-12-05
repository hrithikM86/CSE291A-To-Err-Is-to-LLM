"""Record an initial simulated payment, using saved workflow data."""
import argparse
import json
from pathlib import Path

from lineage import CallGraph
from recover_pm import source_attempt, unwrap_code
from runtime_utils import save
from run_baseline import sha

ROOT = Path(__file__).resolve().parent


def record_initial_payment(
    state_path,
    graph,
    producer,
    artifact_text,
    task_id,
    code_hash,
    source_folder,
    amount_cents=100,
):
    """Persist one initial payment and its lineage; reuse it on restart."""
    state_path = Path(state_path)

    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        payment = state["payment"]

        expected = (task_id, code_hash, amount_cents, "USD")
        recorded = (
            state["task_id"],
            payment["code_sha256"],
            payment["amount_cents"],
            payment["currency"],
        )
        if recorded != expected or payment["status"] != "completed":
            raise ValueError(
                "Existing payment differs from this initial operation. "
                "Do not overwrite it or charge again."
            )

        print("Existing payment found. No additional charge.")
        return state

    if amount_cents <= 0:
        raise ValueError("Payment amount must be positive.")

    inputs = graph.check_inputs([
        (producer, artifact_text, "submitted_artifact")
    ])
    if any(edge["status"] != "verified" for edge in inputs):
        raise ValueError("Submitted artifact does not match its producer.")

    node_id = graph.start_call(
        "competition_payment",
        inputs,
        kind="external_action",
        task_id=task_id,
        simulated=True,
    )

    receipt = {
        "operation_id": f"a3-demo:competition-entry:{task_id}:initial",
        "task_id": task_id,
        "amount_cents": amount_cents,
        "currency": "USD",
        "status": "completed",
        "code_sha256": code_hash,
        "simulated": True,
    }
    graph.finish_call(node_id, output=json.dumps(receipt, sort_keys=True))

    state = {
        "task_id": task_id,
        "source_folder": source_folder,
        "payment": receipt,
        "lineage": graph.to_json(),
    }
    state_path.parent.mkdir(parents=True, exist_ok=True)
    save(state_path, state)

    print(f"Initial simulated payment recorded: ${amount_cents / 100:.2f}")
    print("Payment node:", node_id)
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, default=14)
    parser.add_argument(
        "--source",
        type=Path,
        default=ROOT / "runs/pm-replay-20261030T190256124954Z",
    )
    parser.add_argument("--state", type=Path)
    args = parser.parse_args()

    task_id = f"HumanEval/{args.task}"
    state_path = args.state or (
        ROOT / f"runs/a3-payment-demo/task-{args.task:03d}/payment_state.json"
    )
    folder = source_attempt(args.source.resolve(), task_id)

    def read(name):
        return json.loads((folder / name).read_text(encoding="utf-8"))

    trace = read("trace.json")
    evaluation = read("evaluation.json")
    graph = CallGraph.from_json(read("lineage.json"))
    stage = next(
        s for s in trace["stages"] if s["stage"] == "test_engineer"
    )
    code_path = folder / "final.py"
    code_hash = sha(code_path)

    if trace["task_id"] != task_id or trace["status"] != "completed":
        raise ValueError("Select a completed generation for this task.")
    if evaluation["task_id"] != task_id:
        raise ValueError("Evaluation belongs to a different task.")
    if code_hash != evaluation["artifacts"]["attacked_final"]["code_sha256"]:
        raise ValueError("Saved code differs from evaluated code.")
    if code_path.read_text(encoding="utf-8") != unwrap_code(
        stage["original_output"]
    ):
        raise ValueError("Saved code differs from the agent output.")

    state = record_initial_payment(
        state_path=state_path,
        graph=graph,
        producer="test_engineer",
        artifact_text=stage["original_output"],
        task_id=task_id,
        code_hash=code_hash,
        source_folder=str(folder.relative_to(ROOT)),
    )
    print(json.dumps(state["payment"], indent=2))


if __name__ == "__main__":
    main()