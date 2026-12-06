from agents.chief_of_staff import normalize_parameters
from agents.validation import validate_action


def handle_calendar(task):

    action = task.get("action")

    if action not in (
        "schedule_meeting",
        "create_reminder"
    ):
        raise ValueError("Unsupported calendar action.")

    parameters = normalize_parameters(
        "calendar",
        task.get("parameters", {})
    )

    missing_fields = validate_action(
        action,
        parameters
    )

    preview = (
        f"Title: {parameters.get('title', 'Not provided')}\n"
        f"Date: {parameters.get('date', 'Not provided')}\n"
        f"Time: {parameters.get('time', 'Not provided')}\n"
        f"Timezone: {parameters['timezone']}\n"
        f"Duration: {parameters.get('duration', 'Not provided')}\n"
        f"Attendees: {parameters.get('attendees', [])}\n"
        f"Missing information: {missing_fields or 'None'}\n\n"
        "This event has not been scheduled."
    )

    return {
        "task_id": task.get("task_id"),
        "agent": "calendar",
        "action": action,
        "output": preview,
        "parameters": parameters,
        "missing_fields": missing_fields,
        "requires_approval": True,
        "status": (
            "needs_information"
            if missing_fields
            else "pending_approval"
        ),
        "executed": False
    }