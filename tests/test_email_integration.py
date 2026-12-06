
import pytest

from agents.approval import approve_task, reject_task
from integrations.email_integration import execute_email


def create_email_task():
    return {
        "task_id": "test-email-001",
        "agent": "email",
        "action": "send_email",
        "description": "Send a test email",
        "parameters": {
            "recipients": ["team@example.com"],
            "subject": "Hackathon Meeting",
            "body": "Hello team, this is a test email."
        },
        "requires_approval": True,
        "missing_fields": [],
        "status": "pending_approval",
        "executed": False
    }


def test_approved_email():
    task = approve_task(create_email_task())

    result = execute_email(task)

    assert result["success"] is True
    assert result["simulated"] is True
    assert result["executed"] is False
    assert result["status"] == "simulated"
    assert result["integration"] == "email"
    assert result["reference_id"].startswith("SIM-EMAIL-")
    assert task["executed"] is False


def test_rejected_email():
    task = reject_task(create_email_task())

    with pytest.raises(ValueError):
        execute_email(task)


def test_unapproved_email():
    task = create_email_task()

    with pytest.raises(ValueError):
        execute_email(task)


def test_invalid_recipient():
    task = approve_task(create_email_task())
    task["parameters"]["recipients"] = ["invalid-email"]

    with pytest.raises(ValueError):
        execute_email(task)


def test_already_executed_email():
    task = approve_task(create_email_task())
    task["executed"] = True

    with pytest.raises(ValueError):
        execute_email(task)
