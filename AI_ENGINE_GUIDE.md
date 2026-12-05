# LifePilot AI — AI Engine

## Technologies
- Python
- Google Gemini API
- Python-dotenv
- Pytest

## Available Agents
- Chief of Staff
- Email Agent
- Calendar Agent
- Refund Agent
- Approval Engine
- Orchestration Engine

## Backend Integration

Import the following functions:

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

## Task Statuses

- planned
- drafted
- needs_information
- pending_approval
- approved
- rejected
- failed

## Security Requirements

- Never execute an unapproved external action.
- Store workflows and approvals server-side.
- Verify task ownership.
- Prevent duplicate execution.
- Validate parameters before external execution.
- Never expose API keys.

## Testing

13 automated tests passed.

## Current Limitations

External execution requires integration.
Approval does not mean execution.
AI-generated drafts require user review.
Default timezone is Asia/Kolkata.
