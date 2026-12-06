
from fastapi import APIRouter, HTTPException

from agents.approval import is_ready_for_execution
from integrations.execution_registry import execute_once


def create_simulation_router(workflows, workflow_lock):

    router = APIRouter()

    @router.post(
        "/api/workflows/{workflow_id}/tasks/{task_id}/execute"
    )
    def simulate_task(workflow_id: str, task_id: str):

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
                    if item.get("task_id") == task_id
                ),
                None
            )

            if task is None:
                raise HTTPException(
                    status_code=404,
                    detail="Task not found."
                )

            if not is_ready_for_execution(task):
                raise HTTPException(
                    status_code=400,
                    detail="Task is not approved or ready."
                )

            try:

                result = execute_once(
                    workflow_id,
                    task
                )

            except ValueError as error:

                raise HTTPException(
                    status_code=400,
                    detail=str(error)
                )

            except Exception:

                raise HTTPException(
                    status_code=500,
                    detail="Simulation failed."
                )

            return result

    return router
