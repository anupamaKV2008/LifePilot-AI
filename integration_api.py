
import sys
from pathlib import Path
from threading import RLock
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agents.orchestrator import (
    run_workflow,
    review_workflow_task
)

from integrations.simulation_api import (
    create_simulation_router
)

ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT / "backened"))

from backened.main import app as task_backend


app = FastAPI(
    title="LifePilot AI",
    version="1.0.0"
)

workflows = {}
workflow_lock = RLock()


class WorkflowRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=5000
    )


class ReviewRequest(BaseModel):

    decision: Literal["approve", "reject"]

    edited_output: str | None = None


@app.get("/api/health")
def health():

    return {
        "status": "ok",
        "service": "LifePilot AI",
        "mode": "local_demo",
        "external_execution": False,
        "simulation_enabled": True
    }


@app.post("/api/workflows")
def create_workflow(request: WorkflowRequest):

    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Please enter a request."
        )

    try:

        workflow = run_workflow(
            request.message.strip()
        )

        with workflow_lock:

            workflows[workflow["request_id"]] = workflow

        return workflow

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="AI workflow generation failed. "
                   "Check the Gemini configuration."
        )


@app.post(
    "/api/workflows/{workflow_id}/tasks/{task_id}/review"
)
def review_workflow(
    workflow_id: str,
    task_id: str,
    request: ReviewRequest
):

    with workflow_lock:

        workflow = workflows.get(workflow_id)

        if workflow is None:

            raise HTTPException(
                status_code=404,
                detail="Workflow not found."
            )

        task = next(
            (
                item for item in workflow["tasks"]
                if item["task_id"] == task_id
            ),
            None
        )

        if task is None:

            raise HTTPException(
                status_code=404,
                detail="Task not found."
            )

        if task.get("status") != "pending_approval":

            raise HTTPException(
                status_code=400,
                detail="Task is not awaiting approval."
            )

        if (
            request.decision == "approve"
            and request.edited_output is not None
            and request.edited_output != task.get("output")
        ):

            raise HTTPException(
                status_code=400,
                detail="Edited drafts cannot be approved "
                       "until their parameters are revalidated."
            )

        try:

            updated_workflow = review_workflow_task(
                workflow,
                task_id,
                request.decision
            )

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        workflows[workflow_id] = updated_workflow

        return updated_workflow


# Member 4: Register simulation integration API.

app.include_router(
    create_simulation_router(
        workflows,
        workflow_lock
    )
)


# Preserve the teammate's task management backend.

app.mount("/task-manager", task_backend)


# Serve the main frontend.

app.mount(
    "/",
    StaticFiles(
        directory=str(ROOT / "frontend"),
        html=True
    ),
    name="frontend"
)
