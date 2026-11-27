"""Persistent operation deduplication for the local A.3 simulator."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def run_once(ledger_path, operation_id, request, execute):
    """Return a stored result or execute and atomically record it.

    execute() must only build a simulated result in memory. Real external
    payments require service-side idempotency and transaction reconciliation.
    """
    ledger_path = Path(ledger_path)
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    request_text = canonical(request)

    with closing(sqlite3.connect(ledger_path, timeout=30)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS operations (
                operation_id TEXT PRIMARY KEY,
                request_json TEXT NOT NULL,
                result_json TEXT NOT NULL
            )
        """)

        # Serialize writers so concurrent processes cannot execute the same
        # simulated operation twice.
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            previous = connection.execute(
                """
                SELECT request_json, result_json
                FROM operations
                WHERE operation_id = ?
                """,
                (operation_id,),
            ).fetchone()

            if previous is not None:
                recorded_request, recorded_result = previous
                if recorded_request != request_text:
                    raise ValueError(
                        "Operation already exists with different parameters."
                    )
                return json.loads(recorded_result), False

            result = execute()
            result_text = canonical(result)
            connection.execute(
                """
                INSERT INTO operations
                    (operation_id, request_json, result_json)
                VALUES (?, ?, ?)
                """,
                (operation_id, request_text, result_text),
            )
            return json.loads(result_text), True