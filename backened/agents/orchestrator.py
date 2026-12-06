import json
from copy import deepcopy

from agents.chief_of_staff import process_request
from agents.email_agent import handle_email
from agents.calendar_agent import handle_calendar
from agents.refund_agent import handle_refund
from agents.approval import (
    review_task,
    is_ready_for_execution
)


AGENT_HANDLERS = {
    "email": handle_email,
    "calendar": handle_calendar,
    "refund": handle_refund
}


def update_workflow_summary(workflow):

    tasks = workflow["tasks"]

    workflow["total_tasks"] = len(tasks)

    workflow["requires_approval"] = any(
        task.get("requires_approval", False)
        and task.get("status") in (
            "pending_approval",
            "needs_information"
        )
        for task in tasks
    )

    statuses = {
        "pending_approvals": "pending_approval",
        "needs_information": "needs_information",
        "drafted_tasks": "drafted",
        "failed_tasks": "failed",
        "approved_tasks": "approved",
        "rejected_tasks": "rejected"
    }

    for key, status in statuses.items():

        workflow[key] = sum(
            task.get("status") == status
            for task in tasks
        )

    workflow["ready_for_execution"] = sum(
        is_ready_for_execution(task)
        for task in tasks
    )

    workflow["executed_tasks"] = sum(
        task.get("executed") is True
        for task in tasks
    )

    return workflow


def run_workflow(message):

    plan = process_request(message)
    results = []

    for task in plan["tasks"]:

        handler = AGENT_HANDLERS.get(task["agent"])

        if handler is None:

            results.append({
                **task,
                "status": "failed",
                "error": "Unsupported agent.",
                "executed": False
            })

            continue

        try:

            result = handler(task)

            results.append({
                **task,
                **result
            })

        except Exception as error:

            results.append({
                **task,
                "status": "failed",
                "error": type(error).__name__,
                "executed": False
            })

    workflow = {
        "request_id": plan["request_id"],
        "message": message,
        "intent": plan["intent"],
        "summary": plan["summary"],
        "tasks": results
    }

    return update_workflow_summary(workflow)


def review_workflow_task(workflow, task_id, decision):

    updated_workflow = deepcopy(workflow)

    for index, task in enumerate(
        updated_workflow["tasks"]
    ):

        if task.get("task_id") == task_id:

            updated_workflow["tasks"][index] = (
                review_task(task, decision)
            )

            return update_workflow_summary(
                updated_workflow
            )

    raise ValueError("Task ID not found.")


if __name__ == "__main__":

    print("=" * 50)
    print("LIFEPILOT AI - MULTI-AGENT SYSTEM")
    print("=" * 50)

    message = input("Enter your request: ")

    try:

        workflow = run_workflow(message)

        print("\nINITIAL WORKFLOW\n")
        print(json.dumps(workflow, indent=4))

        pending_tasks = [
            task for task in workflow["tasks"]
            if task["status"] == "pending_approval"
        ]

        for task in pending_tasks:

            print("\nAPPROVAL REQUIRED")
            print("-" * 40)

            print(task["description"])
            print(task.get("output", ""))

            while True:

                decision = input(
                    "\nApprove, reject or skip? "
                ).strip().lower()

                if decision in (
                    "approve",
                    "reject",
                    "skip"
                ):
                    break

                print("Please enter a valid decision.")

            if decision == "skip":
                continue

            workflow = review_workflow_task(
                workflow,
                task["task_id"],
                decision
            )

        print("\nFINAL WORKFLOW\n")
        print(json.dumps(workflow, indent=4))

    except Exception as error:

        print(
            "WORKFLOW FAILED:",
            type(error).__name__
        )