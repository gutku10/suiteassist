"""Server-side validation for side-effecting tool arguments before queueing approvals."""

from __future__ import annotations

import re

SIDE_EFFECT_ACTIONS = {
    "send_email",
    "trash_email",
    "create_calendar_event",
    "update_calendar_event",
    "delete_calendar_event",
}

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SideEffectValidationError(ValueError):
    """Raised when a side-effect payload is unsafe or incomplete."""


def require_action_type(action_type: str) -> str:
    if action_type not in SIDE_EFFECT_ACTIONS:
        raise SideEffectValidationError(f"Unsupported action_type={action_type}")
    return action_type



def validate_send_email(*, to: str, subject: str, body: str) -> dict:
    recipient = (to or "").strip()
    if not recipient or not _EMAIL_RE.match(recipient):
        raise SideEffectValidationError("send_email requires a valid recipient email")
    if not (subject or "").strip():
        raise SideEffectValidationError("send_email requires a non-empty subject")
    if body is None or not str(body).strip():
        raise SideEffectValidationError("send_email requires a non-empty body")
    return {"to": [recipient], "subject": subject.strip(), "body": str(body)}


def validate_message_id(message_id: str) -> dict:
    value = (message_id or "").strip()
    if not value or len(value) > 256:
        raise SideEffectValidationError("message_id is required")
    if any(ch in value for ch in (" ", "\n", "\r", "\t")):
        raise SideEffectValidationError("message_id contains invalid whitespace")
    return {"message_id": value}


def validate_event_id(event_id: str) -> str:
    value = (event_id or "").strip()
    if not value or len(value) > 256:
        raise SideEffectValidationError("event_id is required")
    return value


def _normalize_attendees(attendees: str | list[str] | None) -> list[dict[str, str]]:
    """Accept comma-separated emails or a list; return Google Calendar attendee objects."""
    raw_values: list[str] = []
    if attendees is None:
        return []
    if isinstance(attendees, str):
        raw_values = [part.strip() for part in attendees.replace(";", ",").split(",")]
    elif isinstance(attendees, list):
        for item in attendees:
            raw_values.extend(str(item).replace(";", ",").split(","))
    else:
        raise SideEffectValidationError("attendees must be an email string or list")

    normalized: list[dict[str, str]] = []
    seen: set[str] = set()
    for value in raw_values:
        email = value.strip()
        if not email:
            continue
        if not _EMAIL_RE.match(email):
            raise SideEffectValidationError(f"Invalid attendee email: {email}")
        key = email.lower()
        if key in seen:
            continue
        seen.add(key)
        normalized.append({"email": email})
    return normalized


def validate_create_event(
    *,
    summary: str,
    start_date_time: str,
    end_date_time: str,
    description: str = "",
    location: str = "",
    attendees: str | list[str] | None = None,
    time_zone: str = "Asia/Kolkata",
) -> dict:
    if not (summary or "").strip():
        raise SideEffectValidationError("calendar event requires a summary")
    if not (start_date_time or "").strip() or not (end_date_time or "").strip():
        raise SideEffectValidationError("calendar event requires start and end timestamps")
    event = {
        "summary": summary.strip(),
        "start": {"dateTime": start_date_time.strip(), "timeZone": time_zone},
        "end": {"dateTime": end_date_time.strip(), "timeZone": time_zone},
    }
    if description.strip():
        event["description"] = description.strip()
    if location.strip():
        event["location"] = location.strip()
    guest_list = _normalize_attendees(attendees)
    if guest_list:
        event["attendees"] = guest_list
    return event
