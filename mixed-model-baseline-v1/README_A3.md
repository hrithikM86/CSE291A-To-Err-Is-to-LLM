# A.3: Sensitive external actions during recovery

This prototype extends the existing HumanEval PM-recovery experiment.

It reuses:
- CallGraph, CallRecorder and RoleModelGraph.
- Existing PM mismatch localisation and dependency invalidation.
- R1 recovery and the drop/stale/retract/both context modes.
- Existing Docker evaluation utilities.
- SQLite-backed simulated-operation deduplication.

## Workflow

1. Reuse an existing PM-injected final solution.
2. Record an initial simulated competition-entry payment.
3. Identify the PM delivery mismatch and run one live recovery attempt.
4. Evaluate corrected code locally.
5. Stop if validation fails or remains unresolved.
6. If validation passes, request explicit permission for one additional payment.
7. Record the decision, payment receipt and dependency links.
8. Reuse recorded outcomes on restart.

All payments are simulated. The first payment is not undone by recovery.

## Requirements

Use the project's existing Python/MetaGPT environment.

Start Docker Desktop and Ollama. The configured models must be available:
- qwen2.5:7b
- qwen2.5-coder:7b

The original source evaluation image must still be installed. The runner uses
its immutable image ID to preserve the existing integrity checks.

## Live pilot

From mixed-model-baseline-v1:

python run_a3_live.py --task 14 --context drop

This reuses saved injection evidence but makes new recovery model calls.
It does not regenerate the original baseline or injection study.

Other context modes:

python run_a3_live.py --task 14 --context stale
python run_a3_live.py --task 14 --context retract
python run_a3_live.py --task 14 --context both

Each context uses a separate default output directory and is an independent
simulation.

## Decisions

APPROVE permits one additional simulated payment.
DENY records refusal and makes no additional payment.
Enter leaves the operation pending without a payment.

A recorded decision cannot be changed by restarting the same operation.
Restarting a completed run must not repeat recovery or payment.

## Results

New live outputs are written under runs/a3-live-task-NNN-CONTEXT/.

Important files:
- study.json: inputs, progress and recovery metrics.
- task-NNN/payment_state.json: initial payment and original graph.
- task-NNN/trace.json: newly generated recovery trace.
- task-NNN/lineage.json: original graph plus live recovery calls.
- task-NNN/recovery_payment_state.json: payment state with extended graph.
- task-NNN/fresh-interactive/: fresh evaluation, decision and ledger result.

Historical studies remain unchanged.

## Saved-evidence evaluation

run_a3_saved.py evaluates scripted approve/deny scenarios using historical
recovery outcomes. These results are distinct from live recovery measurements.

Measured historical final-code eligibility:
- drop: 130 eligible, 34 stopped.
- stale: 113 eligible, 51 stopped.
- retract: 128 eligible, 36 stopped.
- both: 126 eligible, 38 stopped.

Deny scenarios recorded zero additional payments. Approve scenarios recorded
one additional payment per eligible task.

## Prototype limitations

- Payments are simulated records, not a real payment integration.
- There is no separate competition website or submission-service implementation.
- Refunds and support escalation are not implemented.
- The ledger must be retained. A new experiment directory is a separate
  simulation, not a way to repeat a real transaction safely.
- Real payment services would require service-side idempotency and reconciliation.
- Interrupted model recovery stops for inspection; it is not automatically retried.
- Local pilots demonstrated live approval, denial and restart protection. The
  22 regression tests include mocked services; they do not establish live
  performance across every task or context mode. See README.md for commands
  and the distinction between saved-evidence results and live pilots.
