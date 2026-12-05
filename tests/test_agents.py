import pytest

from agents.chief_of_staff import normalize_parameters
from agents.calendar_agent import handle_calendar
from agents.approval import (
    approve_task,
    reject_task,
    is_ready_for_execution
)
from agents.orchestrator import (
    run_workflow,
    review_workflow_task,
    update_workflow_summary
)


@pytest.fixture
def calendar_task():

    return {
        "task_id": "test-calendar-001",
        "agent": "calendar",
        "action": "schedule_meeting",
        "description": "Schedule a team meeting",
        "parameters": {
            "title": "Team Meeting",
            "date": "2030-12-05",
            "time": "10:00:00",
            "duration": 30,
            "attendees": ["teammate@example.com"]
        }
    }


def test_calendar_normalization():

    result = normalize_parameters(
        "calendar",
        {
            "datetime": "2030-12-05T10:00:00",
            "duration": "30 minutes",
            "attendees": "teammate@example.com"
        }
    )

    assert result["date"] == "2030-12-05"
    assert result["time"] == "10:00:00"
    assert result["duration_minutes"] == 30
    assert result["timezone"] == "Asia/Kolkata"
    assert result["attendees"] == [
        "teammate@example.com"
    ]


def test_email_normalization():

    result = normalize_parameters(
        "email",
        {"to": "teammate@example.com"}
    )

    assert result["recipients"] == [
        "teammate@example.com"
    ]


def test_calendar_complete(calendar_task):

    result = handle_calendar(calendar_task)

    assert result["status"] == "pending_approval"
    assert result["missing_fields"] == []
    assert result["executed"] is False


def test_calendar_missing_information(calendar_task):

    calendar_task["parameters"].pop("date")

    result = handle_calendar(calendar_task)

    assert result["status"] == "needs_information"
    assert "date" in result["missing_fields"]


def test_approve_task(calendar_task):

    task = handle_calendar(calendar_task)
    result = approve_task(task)

    assert result["status"] == "approved"
    assert is_ready_for_execution(result) is True
    assert result["executed"] is False


def test_reject_task(calendar_task):

    task = handle_calendar(calendar_task)
    result = reject_task(task)

    assert result["status"] == "rejected"
    assert is_ready_for_execution(result) is False


def test_unapproved_task(calendar_task):

    task = handle_calendar(calendar_task)

    assert is_ready_for_execution(task) is False


def test_duplicate_approval(calendar_task):

    task = handle_calendar(calendar_task)
    approved = approve_task(task)

    with pytest.raises(ValueError):
        approve_task(approved)


def test_missing_information_approval(calendar_task):

    calendar_task["parameters"].pop("date")

    task = handle_calendar(calendar_task)

    with pytest.raises(ValueError):
        approve_task(task)


def test_invalid_decision(calendar_task):

    task = handle_calendar(calendar_task)

    workflow = {"tasks": [task]}

    with pytest.raises(ValueError):
        review_workflow_task(
            workflow,
            task["task_id"],
            "invalid"
        )


def test_workflow_summary(calendar_task):

    task = handle_calendar(calendar_task)

    workflow = update_workflow_summary({
        "tasks": [task]
    })

    assert workflow["total_tasks"] == 1
    assert workflow["pending_approvals"] == 1
    assert workflow["executed_tasks"] == 0


def test_workflow_approval(calendar_task):

    task = handle_calendar(calendar_task)

    workflow = {"tasks": [task]}

    result = review_workflow_task(
        workflow,
        task["task_id"],
        "approve"
    )

    assert result["approved_tasks"] == 1
    assert result["pending_approvals"] == 0
    assert result["ready_for_execution"] == 1
    assert result["executed_tasks"] == 0


def test_orchestration(calendar_task, monkeypatch):

    def fake_plan(message):

        return {
            "request_id": "test-request",
            "intent": "schedule meeting",
            "summary": "Prepare meeting",
            "tasks": [calendar_task]
        }

    monkeypatch.setattr(
        "agents.orchestrator.process_request",
        fake_plan
    )

    result = run_workflow("Schedule a meeting")

    assert result["total_tasks"] == 1
    assert result["pending_approvals"] == 1
    assert result["failed_tasks"] == 0