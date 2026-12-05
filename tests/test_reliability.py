import json
import pytest

from agents.chief_of_staff import (
    process_request,
    normalize_parameters,
    parse_ai_response
)

from agents.config import AI_MAX_INPUT_LENGTH

from agents.validation import (
    valid_email,
    valid_duration,
    valid_future_datetime,
    validate_action
)

from agents.email_agent import handle_email
from agents.calendar_agent import handle_calendar
from agents.refund_agent import handle_refund

from agents.approval import (
    approve_task,
    is_ready_for_execution
)


def test_empty_request():
    with pytest.raises(ValueError):
        process_request("   ")


def test_invalid_request_type():
    with pytest.raises(ValueError):
        process_request(None)


def test_oversized_request():
    with pytest.raises(ValueError):
        process_request("a" * (AI_MAX_INPUT_LENGTH + 1))


def test_invalid_json():
    with pytest.raises(ValueError):
        parse_ai_response("Invalid JSON response")


def test_markdown_json():
    result = parse_ai_response(
        '```json\n{"tasks": []}\n```'
    )
    assert result["tasks"] == []


def test_invalid_task_list():
    with pytest.raises(ValueError):
        parse_ai_response('{"tasks": "invalid"}')


def test_duplicate_recipients():
    result = normalize_parameters(
        "email",
        {
            "recipients": [
                "test@example.com",
                "test@example.com"
            ]
        }
    )

    assert result["recipients"] == [
        "test@example.com"
    ]


def test_invalid_email_address():
    assert valid_email("invalid-email") is False
    assert valid_email("test@example.com") is True


def test_invalid_duration():
    assert valid_duration(-30) is False
    assert valid_duration(0) is False
    assert valid_duration(True) is False
    assert valid_duration(1500) is False
    assert valid_duration(30) is True


def test_past_calendar_event():
    assert valid_future_datetime(
        "2000-01-01",
        "10:00:00"
    ) is False


def test_invalid_calendar_date():
    assert valid_future_datetime(
        "2030-02-30",
        "10:00:00"
    ) is False


def test_timezone_conversion():
    result = normalize_parameters(
        "calendar",
        {
            "start_datetime":
                "2030-12-05T10:00:00+00:00"
        }
    )

    assert result["date"] == "2030-12-05"
    assert result["time"] == "15:30:00"
    assert result["timezone"] == "Asia/Kolkata"


def test_duplicate_tasks(monkeypatch):

    task = {
        "agent": "email",
        "action": "draft_email",
        "description": "Draft an email",
        "parameters": {},
        "missing_fields": []
    }

    response = json.dumps({
        "intent": "email",
        "summary": "Prepare an email",
        "tasks": [task, task]
    })

    monkeypatch.setattr(
        "agents.chief_of_staff.generate_response",
        lambda prompt: response
    )

    result = process_request("Draft an email")

    assert len(result["tasks"]) == 1


def test_malformed_json_recovery(monkeypatch):

    responses = iter([
        "Invalid response",
        '{"intent": "test", "tasks": []}'
    ])

    monkeypatch.setattr(
        "agents.chief_of_staff.generate_response",
        lambda prompt: next(responses)
    )

    result = process_request("Test request")

    assert result["tasks"] == []


def test_email_invalid_recipient(monkeypatch):

    monkeypatch.setattr(
        "agents.email_agent.generate_response",
        lambda prompt: json.dumps({
            "subject": "Meeting",
            "body": "Please confirm your availability."
        })
    )

    result = handle_email({
        "task_id": "email-test",
        "action": "send_email",
        "parameters": {
            "recipients": ["invalid-email"]
        }
    })

    assert result["status"] == "needs_information"
    assert "valid_recipients" in result["missing_fields"]
    assert result["executed"] is False


def test_refund_missing_information(monkeypatch):

    monkeypatch.setattr(
        "agents.refund_agent.generate_response",
        lambda prompt: "Refund request draft."
    )

    result = handle_refund({
        "task_id": "refund-test",
        "action": "submit_refund_request",
        "parameters": {}
    })

    assert result["status"] == "needs_information"
    assert "merchant" in result["missing_fields"]
    assert "order_number" in result["missing_fields"]
    assert "reason" in result["missing_fields"]
    assert result["executed"] is False


def test_invalid_parameters_after_approval():

    task = handle_calendar({
        "task_id": "approval-test",
        "action": "schedule_meeting",
        "parameters": {
            "title": "Team Meeting",
            "date": "2035-12-05",
            "time": "10:00:00",
            "duration_minutes": 30,
            "attendees": ["test@example.com"]
        }
    })

    approved = approve_task(task)

    assert is_ready_for_execution(approved) is True

    approved["parameters"]["duration_minutes"] = -30

    assert is_ready_for_execution(approved) is False
