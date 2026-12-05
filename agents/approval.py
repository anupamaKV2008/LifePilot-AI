from datetime import datetime, timezone
from copy import deepcopy


APPROVAL_ACTIONS = {
    "send_email",
    "schedule_meeting",
    "create_reminder",
    "submit_refund_request"
}


def review_task(task, decision):

    if not isinstance(task, dict):
        raise ValueError("Invalid task.")

    if decision not in ("approve", "reject"):
        raise ValueError("Invalid approval decision.")

    reviewed_task = deepcopy(task)

    if reviewed_task.get("action") not in APPROVAL_ACTIONS:
        raise ValueError("This action does not require approval.")

    if not reviewed_task.get("requires_approval"):
        raise ValueError("Approval is not required.")

    if reviewed_task.get("status") != "pending_approval":
        raise ValueError("Task is not awaiting approval.")

    if reviewed_task.get("missing_fields"):
        raise ValueError("Required information is missing.")

    if reviewed_task.get("executed"):
        raise ValueError("Task has already been executed.")

    reviewed_task["approval"] = {
        "decision": decision,
        "reviewed_at": datetime.now(timezone.utc).isoformat()
    }

    if decision == "approve":

        reviewed_task["status"] = "approved"

        reviewed_task["approval_message"] = (
            "Task approved. Awaiting external execution."
        )

    else:

        reviewed_task["status"] = "rejected"

        reviewed_task["approval_message"] = (
            "Task rejected. No action will be performed."
        )

    reviewed_task["executed"] = False

    return reviewed_task


def approve_task(task):
    return review_task(task, "approve")


def reject_task(task):
    return review_task(task, "reject")


def is_ready_for_execution(task):

    return (
        task.get("action") in APPROVAL_ACTIONS
        and task.get("requires_approval") is True
        and task.get("status") == "approved"
        and task.get("approval", {}).get("decision") == "approve"
        and not task.get("missing_fields")
        and task.get("executed") is False
    )


if __name__ == "__main__":

    sample_task = {
        "task_id": "test-001",
        "agent": "calendar",
        "action": "schedule_meeting",
        "requires_approval": True,
        "status": "pending_approval",
        "missing_fields": [],
        "executed": False
    }

    approved = approve_task(sample_task)
    rejected = reject_task(sample_task)

    print("APPROVAL ENGINE TEST")
    print("-" * 40)

    print("Approved task:", approved["status"])
    print("Rejected task:", rejected["status"])

    print(
        "Approved task ready:",
        is_ready_for_execution(approved)
    )

    print(
        "Rejected task ready:",
        is_ready_for_execution(rejected)
    )

    print(
        "Unapproved task ready:",
        is_ready_for_execution(sample_task)
    )

    print(
        "External action executed:",
        approved["executed"]
    )