
import pytest

from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor

from agents.approval import approve_task, reject_task
from integrations.execution_registry import execute_once


def create_task():

    return {
        "task_id": "test-email-001",
        "agent": "email",
        "action": "send_email",
        "parameters": {
            "recipients": ["team@example.com"],
            "subject": "Test Meeting",
            "body": "This is a test email."
        },
        "requires_approval": True,
        "missing_fields": [],
        "status": "pending_approval",
        "executed": False
    }


def test_first_execution(tmp_path):

    db = tmp_path / "test_registry.db"
    task = approve_task(create_task())

    result = execute_once("workflow-001", task, db)

    assert result["success"] is True
    assert result["status"] == "simulated"
    assert result["executed"] is False


def test_duplicate_execution(tmp_path):

    db = tmp_path / "test_registry.db"
    task = approve_task(create_task())

    first = execute_once("workflow-001", task, db)
    second = execute_once("workflow-001", task, db)

    assert second["success"] is False
    assert second["status"] == "duplicate"
    assert second["reference_id"] == first["reference_id"]


def test_changed_task(tmp_path):

    db = tmp_path / "test_registry.db"
    task = approve_task(create_task())

    execute_once("workflow-001", task, db)

    changed = deepcopy(task)
    changed["parameters"]["subject"] = "Changed subject"

    with pytest.raises(ValueError):
        execute_once("workflow-001", changed, db)


def test_different_workflows(tmp_path):

    db = tmp_path / "test_registry.db"
    task = approve_task(create_task())

    first = execute_once("workflow-001", task, db)
    second = execute_once("workflow-002", task, db)

    assert first["success"] is True
    assert second["success"] is True
    assert first["reference_id"] != second["reference_id"]


def test_rejected_task(tmp_path):

    db = tmp_path / "test_registry.db"
    task = reject_task(create_task())

    with pytest.raises(ValueError):
        execute_once("workflow-001", task, db)


def test_unapproved_task(tmp_path):

    db = tmp_path / "test_registry.db"

    with pytest.raises(ValueError):
        execute_once("workflow-001", create_task(), db)


def test_invalid_workflow_id(tmp_path):

    db = tmp_path / "test_registry.db"
    task = approve_task(create_task())

    with pytest.raises(ValueError):
        execute_once("", task, db)


def test_concurrent_duplicate_requests(tmp_path):

    db = tmp_path / "test_registry.db"
    task = approve_task(create_task())

    def simulate():
        return execute_once("workflow-001", task, db)

    with ThreadPoolExecutor(max_workers=2) as pool:

        first = pool.submit(simulate)
        second = pool.submit(simulate)

        results = [
            first.result(),
            second.result()
        ]

    statuses = sorted(
        result["status"] for result in results
    )

    assert statuses == ["duplicate", "simulated"]
    assert results[0]["reference_id"] == results[1]["reference_id"]
