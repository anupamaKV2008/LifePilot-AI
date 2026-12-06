
import pytest

from agents.approval import approve_task, reject_task
from integrations.refund_integration import execute_refund


def create_refund_task():

    return {
        "task_id": "test-refund-001",
        "agent": "refund",
        "action": "submit_refund_request",
        "description": "Request a refund for a cancelled order",
        "parameters": {
            "merchant": "Demo Store",
            "order_number": "ORD-12345",
            "reason": "Order was cancelled",
            "draft": (
                "Dear Support Team, please process "
                "a refund for cancelled order ORD-12345."
            )
        },
        "requires_approval": True,
        "missing_fields": [],
        "status": "pending_approval",
        "executed": False
    }


def test_approved_refund():

    task = approve_task(create_refund_task())
    result = execute_refund(task)

    assert result["success"] is True
    assert result["simulated"] is True
    assert result["executed"] is False
    assert result["status"] == "simulated"
    assert result["reference_id"].startswith("SIM-REFUND-")
    assert result["details"]["order_number"] == "ORD-12345"


def test_rejected_refund():

    task = reject_task(create_refund_task())

    with pytest.raises(ValueError):
        execute_refund(task)


def test_unapproved_refund():

    task = create_refund_task()

    with pytest.raises(ValueError):
        execute_refund(task)


def test_missing_merchant():

    task = approve_task(create_refund_task())
    task["parameters"]["merchant"] = ""

    with pytest.raises(ValueError):
        execute_refund(task)


def test_missing_order_number():

    task = approve_task(create_refund_task())
    task["parameters"]["order_number"] = ""

    with pytest.raises(ValueError):
        execute_refund(task)


def test_missing_refund_draft():

    task = approve_task(create_refund_task())
    task["parameters"]["draft"] = ""

    with pytest.raises(ValueError):
        execute_refund(task)


def test_already_executed_refund():

    task = approve_task(create_refund_task())
    task["executed"] = True

    with pytest.raises(ValueError):
        execute_refund(task)


def test_no_actual_refund():

    task = approve_task(create_refund_task())
    result = execute_refund(task)

    assert "No money has been refunded" in result["message"]
    assert task["executed"] is False
