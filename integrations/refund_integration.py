
from datetime import datetime, timezone
from uuid import uuid4

from agents.approval import is_ready_for_execution
from agents.validation import valid_text


def execute_refund(task):
    """
    Simulate submitting an approved refund request.
    No actual refund request is submitted.
    """

    if not isinstance(task, dict):
        raise ValueError("Invalid task.")

    if task.get("action") != "submit_refund_request":
        raise ValueError("Unsupported refund action.")

    if not is_ready_for_execution(task):
        raise ValueError(
            "Refund task is not approved or ready for execution."
        )

    parameters = task["parameters"]

    draft = parameters.get("draft")

    if not valid_text(draft, 20000):
        raise ValueError(
            "A valid refund request draft is required."
        )

    return {
        "task_id": task.get("task_id"),
        "integration": "refund",
        "action": "submit_refund_request",
        "status": "simulated",
        "success": True,
        "simulated": True,
        "executed": False,
        "reference_id": f"SIM-REFUND-{uuid4().hex[:12]}",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "message": (
            "Refund request simulation successful. "
            "No actual refund request was submitted. "
            "No money has been refunded."
        ),
        "details": {
            "merchant": parameters["merchant"],
            "order_number": parameters["order_number"],
            "reason": parameters["reason"],
            "draft": draft
        }
    }
