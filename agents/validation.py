import re
from datetime import datetime

from agents.config import IST


EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)


def valid_email(value):
    return (
        isinstance(value, str)
        and len(value) <= 254
        and EMAIL_PATTERN.fullmatch(value) is not None
    )


def valid_text(value, max_length=5000):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= max_length
        and not value.strip().startswith("[")
        and value.strip().lower() not in (
            "unknown", "none", "null", "n/a"
        )
    )


def valid_duration(value):
    return (
        type(value) is int
        and 0 < value <= 1440
    )


def valid_future_datetime(date, time):
    try:
        if not isinstance(date, str):
            return False

        if not isinstance(time, str):
            return False

        event = datetime.fromisoformat(
            f"{date}T{time}"
        )

        if event.tzinfo is None:
            event = event.replace(tzinfo=IST)

        return event > datetime.now(IST)

    except (ValueError, TypeError):
        return False


def validate_action(action, parameters):

    if not isinstance(parameters, dict):
        return ["parameters"]

    missing = []

    if action == "send_email":

        recipients = parameters.get("recipients")

        if not isinstance(recipients, list) or not recipients:
            missing.append("recipients")

        elif not all(valid_email(r) for r in recipients):
            missing.append("valid_recipients")

        if not valid_text(parameters.get("subject"), 300):
            missing.append("subject")

        if not valid_text(parameters.get("body"), 20000):
            missing.append("body")

    elif action in (
        "schedule_meeting",
        "create_reminder"
    ):

        if not valid_text(parameters.get("date")):
            missing.append("date")

        if not valid_text(parameters.get("time")):
            missing.append("time")

        if "date" not in missing and "time" not in missing:

            if not valid_future_datetime(
                parameters["date"],
                parameters["time"]
            ):
                missing.append("valid_date_time")

        if not valid_text(parameters.get("title"), 300):
            missing.append("title")

        if action == "schedule_meeting":

            attendees = parameters.get("attendees")

            if not isinstance(attendees, list) or not attendees:
                missing.append("attendees")

            elif not all(valid_email(a) for a in attendees):
                missing.append("valid_attendees")

            duration = parameters.get(
                "duration_minutes",
                parameters.get("duration")
            )

            if not valid_duration(duration):
                missing.append("duration")

    elif action == "submit_refund_request":

        for field in (
            "merchant",
            "order_number",
            "reason"
        ):

            if not valid_text(parameters.get(field)):
                missing.append(field)

    elif action not in (
        "draft_email",
        "draft_refund_request"
    ):
        missing.append("unsupported_action")

    return missing