
import pytest
from datetime import datetime, timedelta
from copy import deepcopy

from agents.config import IST
from agents.approval import approve_task, reject_task

from integrations.execution_manager import (
    execute_task,
    get_supported_actions
)


def create_task(action="send_email"):

    future_date = (
        datetime.now(IST) + timedelta(days=2)
    ).strftime("%Y-%m-%d")

    configurations = {
        "send_email": (
            "email",
            {
                "recipients": ["team@example.com"],
                "subject": "Test Meeting",
                "body": "This is a test email."
            }
        ),
        "schedule_meeting": (
            "calendar",
            {
                "title": "Team Meeting",
                "date": future_date,
                "time": "10:00",
                "timezone": "Asia/Kolkata",
                "duration_minutes": 30,
                "attendees": ["team@example.com"]
            }
        ),
        "create_reminder": (
            "calendar",
            {
                "title": "Project Reminder",
                "date": future_date,
                "time": "11:00",
                "timezone": "Asia/Kolkata"
            }
        ),
        "submit_refund_request": (
            "refund",
            {
                "merchant": "Demo Store",
                "order_number": "ORD-12345",
                "reason": "Cancelled order",
                "draft": "Please refund my cancelled order."
            }
        )
    }

    agent, parameters = configurations[action]

    return {
        "task_id": f"test-{action}",
        "agent": agent,
        "action": action,
        "parameters": parameters,
        "requires_approval": True,
        "missing_fields": [],
        "status": "pending_approval",
        "executed": False
    }


@pytest.mark.parametrize(
    "action",
    [
        "send_email",
        "schedule_meeting",
        "create_reminder",
        "submit_refund_request"
    ]
)
def test_supported_action_execution(action):

    task = approve_task(create_task(action))
    result = execute_task(task)

    assert result["success"] is True
    assert result["simulated"] is True
    assert result["executed"] is False
    assert result["action"] == action
    assert result["status"] == "simulated"


def test_rejected_task():

    task = reject_task(create_task())

    with pytest.raises(ValueError):
        execute_task(task)


def test_unapproved_task():

    with pytest.raises(ValueError):
        execute_task(create_task())


def test_unsupported_action():

    task = create_task()
    task["action"] = "unknown_action"

    with pytest.raises(ValueError):
        execute_task(task)


def test_agent_action_mismatch():

    task = approve_task(create_task())
    task["agent"] = "calendar"

    with pytest.raises(ValueError):
        execute_task(task)


def test_missing_task_id():

    task = approve_task(create_task())
    del task["task_id"]

    with pytest.raises(ValueError):
        execute_task(task)


def test_already_executed_task():

    task = approve_task(create_task())
    task["executed"] = True

    with pytest.raises(ValueError):
        execute_task(task)


def test_invalid_task():

    with pytest.raises(ValueError):
        execute_task(None)


def test_original_task_unchanged():

    task = approve_task(create_task())
    original = deepcopy(task)

    execute_task(task)

    assert task == original


def test_supported_actions():

    assert set(get_supported_actions()) == {
        "send_email",
        "schedule_meeting",
        "create_reminder",
        "submit_refund_request"
    }
