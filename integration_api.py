import sys
import json

from pathlib import Path
from contextlib import closing
from typing import Literal

from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agents.orchestrator import (
    run_workflow,
    review_workflow_task
)

from agents.approval import is_ready_for_execution
from integrations.execution_registry import execute_once

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backened"))

from backened.main import app as task_backend
from database import connect_db
from auth import get_current_user

app = FastAPI(
    title="LifePilot AI",
    version="1.0.0"
)


class WorkflowRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)


class ReviewRequest(BaseModel):
    decision: Literal["approve", "reject"]
    edited_output: str | None = None


def load_workflow(connection, workflow_id, owner_id):

    row = connection.execute(
        """
        SELECT id, workflow_json
        FROM workflows
        WHERE request_id = ? AND owner_id = ?
        """,
        (workflow_id, owner_id)
    ).fetchone()

    if row is None:
        raise HTTPException(404, "Workflow not found.")

    return row[0], json.loads(row[1])


def save_workflow(connection, db_id, workflow):

    connection.execute(
        """
        UPDATE workflows
        SET workflow_json = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (json.dumps(workflow), db_id)
    )

    for task in workflow["tasks"]:

        connection.execute(
            """
            INSERT INTO workflow_tasks
                (workflow_id, task_id, task_json, status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(workflow_id, task_id)
            DO UPDATE SET
                task_json = excluded.task_json,
                status = excluded.status,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                db_id,
                task["task_id"],
                json.dumps(task),
                task["status"]
            )
        )


def find_task(workflow, task_id):

    task = next(
        (
            item for item in workflow["tasks"]
            if item["task_id"] == task_id
        ),
        None
    )

    if task is None:
        raise HTTPException(404, "Task not found.")

    return task


@app.get("/api/health")
def health():

    return {
        "status": "ok",
        "service": "LifePilot AI",
        "authentication": True,
        "persistent_workflows": True,
        "simulation_enabled": True,
        "external_execution": False
    }


@app.post("/api/workflows")
def create_workflow(
    request: WorkflowRequest,
    user: dict = Depends(get_current_user)
):

    message = request.message.strip()

    if not message:
        raise HTTPException(400, "Enter a request.")

    try:
        workflow = run_workflow(message)
    except Exception:
        raise HTTPException(
            502,
            "AI generation failed. Check Gemini configuration."
        )

    with closing(connect_db()) as connection:
        with connection:

            cursor = connection.execute(
                """
                INSERT INTO workflows
                    (owner_id, request_id, message, workflow_json)
                VALUES (?, ?, ?, ?)
                """,
                (
                    user["id"],
                    workflow["request_id"],
                    message,
                    json.dumps(workflow)
                )
            )

            save_workflow(
                connection,
                cursor.lastrowid,
                workflow
            )

    return workflow


@app.get("/api/workflows")
def list_workflows(
    user: dict = Depends(get_current_user)
):

    with closing(connect_db()) as connection:

        rows = connection.execute(
            """
            SELECT workflow_json
            FROM workflows
            WHERE owner_id = ?
            ORDER BY id DESC
            LIMIT 50
            """,
            (user["id"],)
        ).fetchall()

    return [json.loads(row[0]) for row in rows]


@app.get("/api/workflows/{workflow_id}")
def get_workflow(
    workflow_id: str,
    user: dict = Depends(get_current_user)
):

    with closing(connect_db()) as connection:

        _, workflow = load_workflow(
            connection,
            workflow_id,
            user["id"]
        )

    return workflow


@app.post(
    "/api/workflows/{workflow_id}/tasks/{task_id}/review"
)
def review_workflow(
    workflow_id: str,
    task_id: str,
    request: ReviewRequest,
    user: dict = Depends(get_current_user)
):

    with closing(connect_db()) as connection:
        with connection:

            connection.execute("BEGIN IMMEDIATE")

            db_id, workflow = load_workflow(
                connection,
                workflow_id,
                user["id"]
            )

            task = find_task(workflow, task_id)

            if task["status"] != "pending_approval":
                raise HTTPException(
                    400,
                    "Task is not awaiting approval."
                )

            if (
                request.decision == "approve"
                and request.edited_output is not None
                and request.edited_output != task.get("output")
            ):
                raise HTTPException(
                    400,
                    "Edited drafts require revalidation."
                )

            try:
                updated = review_workflow_task(
                    workflow,
                    task_id,
                    request.decision
                )
            except ValueError as error:
                raise HTTPException(400, str(error))

            save_workflow(connection, db_id, updated)

    return updated


@app.post(
    "/api/workflows/{workflow_id}/tasks/{task_id}/execute"
)
def simulate_task(
    workflow_id: str,
    task_id: str,
    user: dict = Depends(get_current_user)
):

    with closing(connect_db()) as connection:
        with connection:

            connection.execute("BEGIN IMMEDIATE")

            db_id, workflow = load_workflow(
                connection,
                workflow_id,
                user["id"]
            )

            task = find_task(workflow, task_id)

            if not is_ready_for_execution(task):
                raise HTTPException(
                    400,
                    "Task is not approved or ready."
                )

            try:
                result = execute_once(workflow_id, task)
            except ValueError as error:
                raise HTTPException(400, str(error))
            except Exception:
                raise HTTPException(500, "Simulation failed.")

            connection.execute(
                """
                UPDATE workflow_tasks
                SET execution_result = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE workflow_id = ? AND task_id = ?
                """,
                (json.dumps(result), db_id, task_id)
            )

    return result


app.mount("/task-manager", task_backend)

app.mount(
    "/",
    StaticFiles(
        directory=str(ROOT / "frontend"),
        html=True
    ),
    name="frontend"
)