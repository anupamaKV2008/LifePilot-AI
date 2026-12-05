from agents.gemini_client import generate_response


def handle_email(task):

    parameters = dict(task.get("parameters", {}))
    action = task.get("action")

    if action not in ("draft_email", "send_email"):
        raise ValueError("Unsupported email action.")

    recipients = (
        parameters.get("recipients")
        or parameters.get("recipient")
        or parameters.get("to")
        or []
    )

    if isinstance(recipients, str):
        recipients = [recipients]

    if not isinstance(recipients, list):
        recipients = []

    parameters["recipients"] = recipients

    prompt = f"""
You are the Email Agent of LifePilot AI.

Original user request:
{task.get("original_request", "")}

Assigned task:
{task.get("description", "")}

Parameters:
{parameters}

Rules:
- Prepare only the assigned email.
- Preserve relevant dates, times and durations.
- Generate a suitable subject and body.
- Use placeholders only for genuinely unknown information.
- Never invent email addresses.
- Never claim an email has been sent.
- Describe unconfirmed meetings as proposed.
- Do not include unrelated tasks.
- Do not invent meeting agendas.
- Use [Your Name] when the sender is unknown.

Return only the email draft.
"""

    draft = generate_response(prompt)

    missing_fields = []

    if action == "send_email" and not recipients:
        missing_fields.append("recipients")

    return {
        "task_id": task.get("task_id"),
        "agent": "email",
        "action": action,
        "output": draft,
        "parameters": parameters,
        "missing_fields": missing_fields,
        "requires_approval": action == "send_email",
        "status": (
            "needs_information"
            if missing_fields
            else "pending_approval"
            if action == "send_email"
            else "drafted"
        ),
        "executed": False
    }