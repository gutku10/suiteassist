"""Server-side validation for side-effecting tool arguments before queueing approvals."""

from __future__ import annotations

import re
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

SIDE_EFFECT_ACTIONS = {
    "send_email",
    "trash_email",
    "create_calendar_event",
    "update_calendar_event",
    "delete_calendar_event",
}

DEFAULT_EVENT_TIMEZONE = "Asia/Kolkata"

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
# Capture wall-clock Y-M-D H:M[:S] from RFC3339 / ISO strings (offset ignored on purpose).
_WALL_CLOCK_RE = re.compile(
    r"(?P<year>\d{4})-(?P<month>\d{2})-(?P<day>\d{2})[T\s]"
    r"(?P<hour>\d{2}):(?P<minute>\d{2})(?::(?P<second>\d{2}))?"
)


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


_EVENT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{5,256}$")
_TIME_RANGE_HINT_RE = re.compile(
    r"(\d{1,2}\s*:\s*\d{2})|(am|pm)|[–—]|to\s+\d",
    re.IGNORECASE,
)


def validate_event_id(event_id: str) -> str:
    """
    Accept Google Calendar event ids only — never human time labels like "7:00 PM–7:30 PM".

    New meetings must use create; update/delete require an id from list/get calendar tools.
    """
    value = (event_id or "").strip()
    if not value or len(value) > 256:
        raise SideEffectValidationError("event_id is required")
    if any(ch in value for ch in (" ", "\n", "\r", "\t")):
        raise SideEffectValidationError(
            "event_id looks like a time label, not a Google Calendar id. "
            "For a new meeting use request_create_calendar_event. "
            "To change an existing meeting, first list_calendar_events / get_calendar_event "
            "and pass that event's id field."
        )
    if _TIME_RANGE_HINT_RE.search(value) or not _EVENT_ID_RE.match(value):
        raise SideEffectValidationError(
            "event_id must be the Google Calendar event id (from list/get tools), "
            "not a time range or title. Use request_create_calendar_event for new meetings."
        )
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


def normalize_event_datetime(raw: str, time_zone: str = DEFAULT_EVENT_TIMEZONE) -> str:
    """
    Build an RFC3339 timestamp in ``time_zone`` from the wall-clock digits in ``raw``.

    Models often convert "10 PM IST" to ``16:30`` UTC and then wrongly attach ``+05:30``,
    which Google stores as 4:30 PM. We ignore any offset/Z on the input and treat
    hour/minute as local time in ``time_zone`` (e.g. 10 PM → ``…T22:00:00+05:30``).
    """
    value = (raw or "").strip()
    if not value:
        raise SideEffectValidationError("calendar event requires start and end timestamps")
    match = _WALL_CLOCK_RE.search(value)
    if match is None:
        raise SideEffectValidationError(
            f"Invalid datetime '{raw}'. Use local wall time like 2026-12-12T22:00:00 "
            f"in {time_zone} (do not convert to UTC)."
        )
    try:
        tz = ZoneInfo(time_zone)
    except ZoneInfoNotFoundError as exc:
        raise SideEffectValidationError(f"Unknown time zone: {time_zone}") from exc

    local = datetime(
        int(match.group("year")),
        int(match.group("month")),
        int(match.group("day")),
        int(match.group("hour")),
        int(match.group("minute")),
        int(match.group("second") or "0"),
        tzinfo=tz,
    )
    return local.isoformat(timespec="seconds")


def validate_create_event(
    *,
    summary: str,
    start_date_time: str,
    end_date_time: str,
    description: str = "",
    location: str = "",
    attendees: str | list[str] | None = None,
    time_zone: str = DEFAULT_EVENT_TIMEZONE,
) -> dict:
    if not (summary or "").strip():
        raise SideEffectValidationError("calendar event requires a summary")
    start_normalized = normalize_event_datetime(start_date_time, time_zone)
    end_normalized = normalize_event_datetime(end_date_time, time_zone)
    if start_normalized >= end_normalized:
        raise SideEffectValidationError("calendar event end must be after start")
    event = {
        "summary": summary.strip(),
        "start": {"dateTime": start_normalized, "timeZone": time_zone},
        "end": {"dateTime": end_normalized, "timeZone": time_zone},
    }
    if description.strip():
        event["description"] = description.strip()
    if location.strip():
        event["location"] = location.strip()
    guest_list = _normalize_attendees(attendees)
    if guest_list:
        event["attendees"] = guest_list
    return event
