from agents.gemini_client import generate_response


def handle_refund(task):

    parameters = dict(task.get("parameters", {}))
    action = task.get("action")

    if action not in (
        "draft_refund_request",
        "submit_refund_request"
    ):
        raise ValueError("Unsupported refund action.")

    missing_fields = []

    if action == "submit_refund_request":

        required_fields = [
            "order_number",
            "merchant",
            "reason"
        ]

        missing_fields = [
            field for field in required_fields
            if not parameters.get(field)
        ]

    prompt = f"""
You are the Refund Agent of LifePilot AI.

Prepare a professional refund request.

Task: {task.get("description", "")}
Parameters: {parameters}

Strict rules:
- LifePilot AI is an assistant, not a merchant.
- Never assume the seller's identity.
- Use [Merchant Name] if the seller is unknown.
- Use [Order Number] for unknown order numbers.
- Use placeholders for other missing details.
- Do not invent transaction details.
- Do not invent refund policies.
- Do not exaggerate the product damage.
- Only include facts provided by the user.
- Never claim that a refund has been submitted
  or approved.

Return only the refund request draft.
"""

    draft = generate_response(prompt)

    return {
        "task_id": task.get("task_id"),
        "agent": "refund",
        "action": action,
        "output": draft,
        "parameters": parameters,
        "missing_fields": missing_fields,
        "requires_approval": (
            action == "submit_refund_request"
        ),
        "status": (
            "needs_information"
            if missing_fields
            else "pending_approval"
            if action == "submit_refund_request"
            else "drafted"
        ),
        "executed": False
    }