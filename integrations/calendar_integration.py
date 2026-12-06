
from datetime import datetime, timezone
from uuid import uuid4

from agents.approval import is_ready_for_execution


def execute_calendar(task):
    """
    Simulate an approved calendar meeting or reminder.
    No real calendar event is created.
    """

    if not isinstance(task, dict):
        raise ValueError("Invalid task.")

    action = task.get("action")

    if action not in (
        "schedule_meeting",
        "create_reminder"
    ):
        raise ValueError("Unsupported calendar action.")

    if not is_ready_for_execution(task):
        raise ValueError(
            "Calendar task is not approved or ready for execution."
        )

    parameters = task["parameters"]

    details = {
        "title": parameters["title"],
        "date": parameters["date"],
        "time": parameters["time"],
        "timezone": parameters.get(
            "timezone",
            "Asia/Kolkata"
        )
    }

    if action == "schedule_meeting":

        details["attendees"] = list(
            parameters["attendees"]
        )

        details["duration_minutes"] = parameters.get(
            "duration_minutes",
            parameters.get("duration")
        )

        reference_prefix = "SIM-MEETING"

        message = (
            "Meeting simulation successful. "
            "No actual meeting was scheduled."
        )

    else:

        reference_prefix = "SIM-REMINDER"

        message = (
            "Reminder simulation successful. "
            "No actual reminder was created."
        )

    return {
        "task_id": task.get("task_id"),
        "integration": "calendar",
        "action": action,
        "status": "simulated",
        "success": True,
        "simulated": True,
        "executed": False,
        "reference_id": (
            f"{reference_prefix}-{uuid4().hex[:12]}"
        ),
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "message": message,
        "details": details
    }
