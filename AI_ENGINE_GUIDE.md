# LifePilot AI - AI Engine Integration Guide

## 1. Overview

LifePilot AI is a multi-agent personal assistant that
converts natural language requests into structured tasks,
delegates them to specialized agents, and requires human
approval before supported external actions.

## 2. AI Engine Components

- Chief of Staff: Intent recognition and task delegation.
- Email Agent: Email subject and body generation.
- Calendar Agent: Meeting and reminder preparation.
- Refund Agent: Refund request generation.
- Approval Engine: Human approval and rejection.
- Orchestrator: Multi-agent workflow management.
- Validation Engine: Parameter and input validation.
- Gemini Client: AI communication and automatic retries.
- Configuration: Centralized environment settings.

## 3. Installation

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Copy .env.example to .env if .env does not already exist.

Configure your own Gemini API key.

Never commit the actual .env file to GitHub.

## 4. Backend Integration

Import the AI engine:

```python
from agents.orchestrator import (
    run_workflow,
    review_workflow_task
)
```

Generate a workflow:

```python
workflow = run_workflow(user_message)
```

Approve a task:

```python
workflow = review_workflow_task(
    workflow,
    task_id,
    "approve"
)
```

Reject a task:

```python
workflow = review_workflow_task(
    workflow,
    task_id,
    "reject"
)
```

The backend must store the updated workflow after every
approval or rejection.

## 5. Workflow Response Fields

- request_id
- message
- intent
- summary
- tasks
- total_tasks
- requires_approval
- pending_approvals
- needs_information
- drafted_tasks
- failed_tasks
- approved_tasks
- rejected_tasks
- ready_for_execution
- executed_tasks

## 6. Individual Task Fields

- task_id
- agent
- action
- description
- original_request
- parameters
- missing_fields
- requires_approval
- status
- executed
- output
- approval (after review)
- approval_message (after review)

## 7. Task Statuses

- drafted: Draft generated successfully.
- pending_approval: Waiting for user approval.
- needs_information: Required information is missing.
- approved: User approved the proposed action.
- rejected: User rejected the proposed action.
- failed: Task processing failed.

Approval does not mean execution.

## 8. Frontend Integration

Display each task as an individual card containing:

- Agent name
- Task description
- Generated output
- Task status
- Missing information, if applicable

Show Approve and Reject buttons only when the task
status is pending_approval.

Display approved tasks as approved, not completed.

Do not claim an email was sent, a meeting was scheduled,
or a refund was submitted unless execution is confirmed.

## 9. Integration and Execution Safety

Use the following helper to check local readiness:

```python
from agents.approval import is_ready_for_execution
```

External integrations must independently verify:

- Authenticated user identity.
- Workflow and task ownership.
- Persisted approval decision.
- Approved parameter integrity.
- Required external permissions.
- Duplicate execution prevention.
- Successful provider response.

The readiness helper alone is not an authorization
or security boundary.

External execution is not implemented by the AI engine.

## 10. Testing

Run automated tests:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -q
```

Verified result: 30 tests passed.

Run the live multi-agent demonstration:

```powershell
.\.venv\Scripts\python.exe -m agents.orchestrator
```

Verified live test:

- Total tasks: 3
- Approved tasks: 1
- Drafted tasks: 2
- Failed tasks: 0
- Executed tasks: 0

## 11. Current Limitations

- External actions require separate integrations.
- AI-generated drafts may omit or misinterpret details.
- Duplicate detection is limited to matching tasks
  within an individual workflow.
- Calendar timezone defaults to Asia/Kolkata.
- Persistent storage and authentication depend on
  backend integration.
- Real provider execution has not been verified.

## 12. GitHub Collaboration

AI engine branch: ai-engine

Backend, frontend and integrations should be developed
in their respective branches.

Merge into main after integration and verification.

Do not commit API keys, private environment files,
virtual environments or local databases.