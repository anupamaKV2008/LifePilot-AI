
from agents.approval import is_ready_for_execution

from integrations.email_integration import execute_email
from integrations.calendar_integration import execute_calendar
from integrations.refund_integration import execute_refund


ACTION_HANDLERS = {
    "send_email": execute_email,
    "schedule_meeting": execute_calendar,
    "create_reminder": execute_calendar,
    "submit_refund_request": execute_refund
}


ACTION_AGENTS = {
    "send_email": "email",
    "schedule_meeting": "calendar",
    "create_reminder": "calendar",
    "submit_refund_request": "refund"
}


def execute_task(task):
    """
    Route an approved task to its simulation adapter.

    This function does not perform real external actions.
    Persistent authorization and duplicate prevention
    must be enforced by the backend.
    """

    if not isinstance(task, dict):
        raise ValueError("Invalid task.")

    task_id = task.get("task_id")

    if not isinstance(task_id, str) or not task_id.strip():
        raise ValueError("A valid task ID is required.")

    action = task.get("action")

    if not isinstance(action, str):
        raise ValueError("Invalid task action.")

    handler = ACTION_HANDLERS.get(action)

    if handler is None:
        raise ValueError("Unsupported integration action.")

    if task.get("agent") != ACTION_AGENTS[action]:
        raise ValueError("Agent and action do not match.")

    if not is_ready_for_execution(task):
        raise ValueError(
            "Task is not approved or ready for execution."
        )

    return handler(task)


def get_supported_actions():
    """
    Return the supported simulation actions.
    """

    return list(ACTION_HANDLERS.keys())
