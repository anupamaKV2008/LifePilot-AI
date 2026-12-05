from datetime import datetime


def handle_calendar(task):

    parameters = dict(task.get("parameters", {}))
    action = task.get("action")

    if action not in (
        "schedule_meeting",
        "create_reminder"
    ):
        raise ValueError("Unsupported calendar action.")

    start_time = parameters.get("start_time")

    if start_time:
        try:
            start = datetime.fromisoformat(start_time)
            parameters["date"] = start.date().isoformat()
            parameters["time"] = start.time().isoformat()
        except (ValueError, TypeError):
            pass

    if parameters.get("duration_minutes"):
        parameters["duration"] = parameters["duration_minutes"]

    required_fields = ["date", "time"]

    if action == "schedule_meeting":
        required_fields.extend(["attendees", "duration"])

    missing_fields = [
        field for field in required_fields
        if not parameters.get(field)
    ]

    if parameters.get("date") and parameters.get("time"):
        try:
            datetime.fromisoformat(
                f"{parameters['date']}T{parameters['time']}"
            )
        except (ValueError, TypeError):
            missing_fields.append("valid_date_time")

    preview = (
        f"Title: {parameters.get('title', 'Calendar event')}\n"
        f"Date: {parameters.get('date', 'Not provided')}\n"
        f"Time: {parameters.get('time', 'Not provided')}\n"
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