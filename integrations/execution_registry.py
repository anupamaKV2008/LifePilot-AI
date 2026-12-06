
import sqlite3
import json
import hashlib

from pathlib import Path
from contextlib import closing

from integrations.execution_manager import execute_task


DATABASE_PATH = Path(__file__).with_name(
    "simulation_registry.db"
)


def execute_once(
    workflow_id,
    task,
    db_path=DATABASE_PATH
):
    """
    Run an approved simulation once per workflow/task pair.

    This is a simulation registry, not an authorization
    system or a real provider execution guarantee.
    """

    if not isinstance(workflow_id, str):
        raise ValueError("Invalid workflow ID.")

    if not workflow_id.strip():
        raise ValueError("Workflow ID is required.")

    if not isinstance(task, dict):
        raise ValueError("Invalid task.")

    task_id = task.get("task_id")

    if not isinstance(task_id, str) or not task_id.strip():
        raise ValueError("Valid task ID is required.")

    task_json = json.dumps(
        task,
        sort_keys=True,
        separators=(",", ":")
    )

    fingerprint = hashlib.sha256(
        task_json.encode("utf-8")
    ).hexdigest()

    with closing(sqlite3.connect(db_path, timeout=10)) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS simulations (
                    workflow_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    fingerprint TEXT NOT NULL,
                    reference_id TEXT NOT NULL,
                    PRIMARY KEY (workflow_id, task_id)
                )
            """)

            connection.execute("BEGIN IMMEDIATE")

            existing = connection.execute(
                """
                SELECT fingerprint, reference_id
                FROM simulations
                WHERE workflow_id = ? AND task_id = ?
                """,
                (workflow_id, task_id)
            ).fetchone()

            if existing is not None:

                if existing[0] != fingerprint:
                    raise ValueError(
                        "Task changed after simulation."
                    )

                return {
                    "task_id": task_id,
                    "status": "duplicate",
                    "success": False,
                    "simulated": True,
                    "executed": False,
                    "reference_id": existing[1],
                    "message": (
                        "Task was already simulated. "
                        "Duplicate simulation prevented."
                    )
                }

            result = execute_task(task)

            connection.execute(
                """
                INSERT INTO simulations (
                    workflow_id,
                    task_id,
                    fingerprint,
                    reference_id
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    workflow_id,
                    task_id,
                    fingerprint,
                    result["reference_id"]
                )
            )

            return result
