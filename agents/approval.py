from datetime import datetime, timezone
from copy import deepcopy

from agents.validation import validate_action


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

    action = reviewed_task.get("action")

    if action not in APPROVAL_ACTIONS:
        raise ValueError("Unsupported approval action.")

    if reviewed_task.get("requires_approval") is not True:
        raise ValueError("Approval is not required.")

    if reviewed_task.get("status") != "pending_approval":
        raise ValueError("Task is not awaiting approval.")

    if reviewed_task.get("executed") is not False:
        raise ValueError("Invalid execution state.")

    if decision == "approve":

        missing = validate_action(
            action,
            reviewed_task.get("parameters")
        )

        if missing or reviewed_task.get("missing_fields"):
            raise ValueError(
                "Required information is missing or invalid."
            )

    reviewed_task["approval"] = {
        "decision": decision,
        "reviewed_at": datetime.now(
            timezone.utc
        ).isoformat()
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

    if not isinstance(task, dict):
        return False

    approval = task.get("approval")

    if not isinstance(approval, dict):
        return False

    return (
        task.get("action") in APPROVAL_ACTIONS
        and task.get("requires_approval") is True
        and task.get("status") == "approved"
        and approval.get("decision") == "approve"
        and not task.get("missing_fields")
        and task.get("executed") is False
        and not validate_action(
            task.get("action"),
            task.get("parameters")
        )
    )