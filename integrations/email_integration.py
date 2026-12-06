
from datetime import datetime, timezone
from uuid import uuid4

from agents.approval import is_ready_for_execution


def execute_email(task):
    """
    Simulate sending an approved email.
    No real email is sent.
    """

    if not isinstance(task, dict):
        raise ValueError("Invalid task.")

    if task.get("action") != "send_email":
        raise ValueError("Unsupported email action.")

    if not is_ready_for_execution(task):
        raise ValueError(
            "Email task is not approved or ready for execution."
        )

    parameters = task["parameters"]

    return {
        "task_id": task.get("task_id"),
        "integration": "email",
        "action": "send_email",
        "status": "simulated",
        "success": True,
        "simulated": True,
        "executed": False,
        "reference_id": f"SIM-EMAIL-{uuid4().hex[:12]}",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": (
            "Email simulation successful. "
            "No actual email was sent."
        ),
        "details": {
            "recipients": list(parameters["recipients"]),
            "subject": parameters["subject"],
            "body": parameters["body"]
        }
    }
