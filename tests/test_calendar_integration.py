
import pytest
from datetime import datetime, timedelta

from agents.config import IST
from agents.approval import approve_task, reject_task
from integrations.calendar_integration import execute_calendar


def create_calendar_task(action="schedule_meeting"):

    future_date = (
        datetime.now(IST) + timedelta(days=2)
    ).strftime("%Y-%m-%d")

    return {
        "task_id": "test-calendar-001",
        "agent": "calendar",
        "action": action,
        "description": "Hackathon team meeting",
        "parameters": {
            "title": "Hackathon Meeting",
            "date": future_date,
            "time": "10:00",
            "timezone": "Asia/Kolkata",
            "duration_minutes": 30,
            "attendees": ["team@example.com"]
        },
        "requires_approval": True,
        "missing_fields": [],
        "status": "pending_approval",
        "executed": False
    }


def test_approved_meeting():

    task = approve_task(create_calendar_task())
    result = execute_calendar(task)

    assert result["success"] is True
    assert result["simulated"] is True
    assert result["executed"] is False
    assert result["status"] == "simulated"
    assert result["reference_id"].startswith("SIM-MEETING-")
    assert result["details"]["duration_minutes"] == 30


def test_approved_reminder():

    task = approve_task(
        create_calendar_task("create_reminder")
    )

    result = execute_calendar(task)

    assert result["success"] is True
    assert result["simulated"] is True
    assert result["executed"] is False
    assert result["reference_id"].startswith("SIM-REMINDER-")


def test_rejected_meeting():

    task = reject_task(create_calendar_task())

    with pytest.raises(ValueError):
        execute_calendar(task)


def test_unapproved_meeting():

    task = create_calendar_task()

    with pytest.raises(ValueError):
        execute_calendar(task)


def test_invalid_date():

    task = approve_task(create_calendar_task())

    task["parameters"]["date"] = "2000-01-01"

    with pytest.raises(ValueError):
        execute_calendar(task)


def test_invalid_duration():

    task = approve_task(create_calendar_task())

    task["parameters"]["duration_minutes"] = -30

    with pytest.raises(ValueError):
        execute_calendar(task)


def test_already_executed_meeting():

    task = approve_task(create_calendar_task())

    task["executed"] = True

    with pytest.raises(ValueError):
        execute_calendar(task)


def test_timezone_preserved():

    task = approve_task(create_calendar_task())

    result = execute_calendar(task)

    assert result["details"]["timezone"] == "Asia/Kolkata"
