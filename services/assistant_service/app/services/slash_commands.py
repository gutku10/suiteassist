"""Deterministic chat slash commands for fast calendar/gmail day briefs."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Literal
from zoneinfo import ZoneInfo

from app.clients.google_client import GoogleClient, GoogleServiceError
from app.clients.memory_client import MemoryClient, MemoryServiceError

USER_TIMEZONE = "Asia/Kolkata"
HELP_TEXT = (
    "Supported commands:\n"
    "- `/summary [day] [important]` — Gmail + Calendar for that day\n"
    "- `/gmail [day] [important]` — Gmail for that day\n"
    "- `/calendar [day] [important]` — Calendar for that day\n"
    "\n"
    "Day can be `today`, `tomorrow`, `yesterday`, a weekday (`monday`), or `YYYY-MM-DD`.\n"
    "Add `important` to keep only high-signal items (e.g. `/summary important`).\n"
    "Examples: `/summary`, `/gmail tomorrow`, `/summary important`, `/calendar 2026-12-15`"
)

CommandName = Literal["summary", "gmail", "calendar", "help"]

_IMPORTANT_EVENT_WORDS = (
    "interview",
    "board",
    "investor",
    "launch",
    "1:1",
    "1-1",
    "one-on-one",
    "one on one",
    "demo",
    "review",
    "deadline",
    "kickoff",
    "all-hands",
    "offer",
    "negotiation",
)

_WEEKDAYS = {
    "monday": 0,
    "mon": 0,
    "tuesday": 1,
    "tue": 1,
    "tues": 1,
    "wednesday": 2,
    "wed": 2,
    "thursday": 3,
    "thu": 3,
    "thur": 3,
    "thurs": 3,
    "friday": 4,
    "fri": 4,
    "saturday": 5,
    "sat": 5,
    "sunday": 6,
    "sun": 6,
}

_IMPORTANT_TOKENS = {"important", "priority", "urgent", "focus"}


@dataclass(frozen=True)
class SlashCommand:
    name: CommandName
    target_day: date | None = None
    important_only: bool = False
    raw: str = ""


def parse_slash_command(text: str, *, today: date | None = None) -> SlashCommand | None:
    """Return a SlashCommand when the message starts with `/`, else None."""
    cleaned = (text or "").strip()
    if not cleaned.startswith("/"):
        return None

    local_today = today or datetime.now(ZoneInfo(USER_TIMEZONE)).date()
    parts = cleaned.split()
    head = parts[0].lower()
    args = [part.lower() for part in parts[1:]]

    if head in {"/summary", "/summarize"}:
        return _command_from_args("summary", args, local_today, cleaned)

    if head in {"/gmail", "/mail", "/email"}:
        return _command_from_args("gmail", args, local_today, cleaned)

    if head in {"/calendar", "/calender", "/cal"}:
        return _command_from_args("calendar", args, local_today, cleaned)

    return SlashCommand(name="help", raw=cleaned)


def _command_from_args(
    name: CommandName,
    args: list[str],
    today: date,
    raw: str,
) -> SlashCommand:
    important_only = False
    day_token: str | None = None
    for arg in args:
        if arg in _IMPORTANT_TOKENS:
            important_only = True
            continue
        if day_token is None:
            day_token = arg
            continue
        return SlashCommand(name="help", raw=raw)

    target_day = today
    if day_token is not None:
        resolved = resolve_day_token(day_token, today=today)
        if resolved is None:
            return SlashCommand(name="help", raw=raw)
        target_day = resolved

    return SlashCommand(
        name=name,
        target_day=target_day,
        important_only=important_only,
        raw=raw,
    )


def resolve_day_token(token: str, *, today: date) -> date | None:
    """Parse today/tomorrow/yesterday/weekday/YYYY-MM-DD into a date."""
    value = (token or "").strip().lower()
    if not value:
        return today
    if value in {"today"}:
        return today
    if value in {"tomorrow", "tmrw", "tmr"}:
        return today + timedelta(days=1)
    if value in {"yesterday"}:
        return today - timedelta(days=1)
    if value in _WEEKDAYS:
        target = _WEEKDAYS[value]
        delta = (target - today.weekday()) % 7
        return today + timedelta(days=delta)
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def run_slash_command(user_id: str, command: SlashCommand) -> str:
    """Execute a slash command and return markdown for the chat reply."""
    if command.name == "help" or command.target_day is None:
        return HELP_TEXT

    google = GoogleClient(user_id)
    try:
        status = google.status()
    except GoogleServiceError:
        return "I couldn’t reach Google right now. Try again in a moment."

    if not status.get("connected"):
        return "Google isn’t connected yet. Connect Gmail and Calendar in Settings, then retry."

    local_tz = ZoneInfo(USER_TIMEZONE)
    target_day = command.target_day
    time_min, time_max = _day_bounds_rfc3339(target_day, local_tz)
    memory_terms = _load_memory_terms(user_id) if command.important_only else []

    try:
        if command.name == "calendar":
            events_payload = google.list_events(
                time_min=time_min,
                time_max=time_max,
                max_results=40 if command.important_only else 30,
            )
            if command.important_only:
                events_payload = {
                    "items": _filter_important_events(
                        _event_items(events_payload),
                        memory_terms,
                    )
                }
            return _format_calendar_brief(
                target_day,
                events_payload,
                important_only=command.important_only,
            )

        if command.name == "gmail":
            emails_payload = google.search_emails(
                query=_gmail_day_query(target_day, important_only=command.important_only),
                max_results=12 if command.important_only else 8,
            )
            email_details = _hydrate_emails(
                google,
                emails_payload,
                limit=8,
            )
            if command.important_only:
                email_details = _filter_important_emails(email_details, memory_terms)
            return _format_gmail_brief(
                target_day,
                email_details,
                important_only=command.important_only,
            )

        events_payload = google.list_events(
            time_min=time_min,
            time_max=time_max,
            max_results=40 if command.important_only else 30,
        )
        emails_payload = google.search_emails(
            query=_gmail_day_query(target_day, important_only=command.important_only),
            max_results=12 if command.important_only else 8,
        )
        email_details = _hydrate_emails(google, emails_payload, limit=8)
        if command.important_only:
            events_payload = {
                "items": _filter_important_events(_event_items(events_payload), memory_terms)
            }
            email_details = _filter_important_emails(email_details, memory_terms)
        return _format_summary_brief(
            target_day,
            events_payload,
            email_details,
            important_only=command.important_only,
        )
    except GoogleServiceError:
        return "Google returned an error while loading that brief. Check the connection and try again."


def _load_memory_terms(user_id: str) -> list[str]:
    try:
        payload = MemoryClient(user_id).list_memories(
            query="preferences priorities people commitments",
            limit=20,
            semantic=True,
        )
    except MemoryServiceError:
        return []
    items = payload.get("items") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        return []
    terms: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        content = str(item.get("content") or "").lower()
        for token in content.replace(",", " ").split():
            cleaned = "".join(ch for ch in token if ch.isalnum() or ch in {"@", ".", "-", "_"})
            if len(cleaned) >= 4:
                terms.append(cleaned)
    return terms


def _gmail_day_query(day: date, *, important_only: bool = False) -> str:
    """Gmail search window for a local calendar day (after inclusive, before exclusive)."""
    nxt = day + timedelta(days=1)
    query = (
        f"in:inbox after:{day.year}/{day.month}/{day.day} "
        f"before:{nxt.year}/{nxt.month}/{nxt.day}"
    )
    if important_only:
        query = f"{query} is:important"
    return query


def _event_importance_score(event: dict[str, Any], memory_terms: list[str]) -> int:
    score = 0
    attendees = event.get("attendees") or []
    if isinstance(attendees, list) and len(attendees) >= 1:
        score += 2
    if isinstance(attendees, list) and len(attendees) >= 3:
        score += 1
    # Guest declines/tentatives are high-signal — surface in /summary important.
    declined, tentative = _attendee_response_groups(event)
    if declined:
        score += 4
    if tentative:
        score += 2

    blob = " ".join(
        [
            str(event.get("summary") or ""),
            str(event.get("description") or ""),
            str(event.get("location") or ""),
        ]
    ).lower()
    for word in _IMPORTANT_EVENT_WORDS:
        if word in blob:
            score += 3
    for term in memory_terms:
        if term in blob:
            score += 2

    start = event.get("start") or {}
    end = event.get("end") or {}
    if isinstance(start, dict) and isinstance(end, dict):
        start_dt = _parse_dt(str(start.get("dateTime") or ""))
        end_dt = _parse_dt(str(end.get("dateTime") or ""))
        if start_dt and end_dt:
            minutes = (end_dt - start_dt).total_seconds() / 60
            if minutes >= 45:
                score += 1
    return score


def _filter_important_events(
    events: list[dict[str, Any]],
    memory_terms: list[str],
) -> list[dict[str, Any]]:
    scored = [(_event_importance_score(event, memory_terms), event) for event in events]
    keep = [event for score, event in scored if score >= 2]
    if keep:
        keep.sort(
            key=lambda event: _event_importance_score(event, memory_terms),
            reverse=True,
        )
        return keep[:8]
    # Fallback: top scored items if nothing crossed the bar.
    scored.sort(key=lambda item: item[0], reverse=True)
    return [event for score, event in scored if score > 0][:5]


def _email_importance_score(message: dict[str, Any], memory_terms: list[str]) -> int:
    score = 0
    label_ids = set(message.get("labelIds") or [])
    if "IMPORTANT" in label_ids:
        score += 4
    if "STARRED" in label_ids:
        score += 2
    if "UNREAD" in label_ids:
        score += 1
    subject, sender = _extract_email_headers(message)
    blob = f"{subject} {sender} {message.get('snippet', '')}".lower()
    # Calendar RSVP reply emails (Declined:/Accepted:/Tentative:).
    if subject.lower().startswith(("declined:", "accepted:", "tentative:")):
        score += 4
    for word in _IMPORTANT_EVENT_WORDS:
        if word in blob:
            score += 2
    for term in memory_terms:
        if term in blob:
            score += 2
    return score


def _filter_important_emails(
    emails: list[dict[str, Any]],
    memory_terms: list[str],
) -> list[dict[str, Any]]:
    scored = [(_email_importance_score(email, memory_terms), email) for email in emails]
    keep = [email for score, email in scored if score >= 2]
    if keep:
        keep.sort(key=lambda email: _email_importance_score(email, memory_terms), reverse=True)
        return keep[:8]
    scored.sort(key=lambda item: item[0], reverse=True)
    return [email for score, email in scored if score > 0][:5]


def _hydrate_emails(
    google: GoogleClient,
    list_payload: dict[str, Any],
    *,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Gmail list returns ids only; fetch a few message payloads for the skim."""
    stubs = _email_items(list_payload)[:limit]
    details: list[dict[str, Any]] = []
    for stub in stubs:
        message_id = str(stub.get("id") or "").strip()
        if not message_id:
            continue
        try:
            details.append(google.get_email(message_id))
        except GoogleServiceError:
            details.append({"id": message_id, "subject": "(Could not load message)"})
    return details


def _day_bounds_rfc3339(day: date, tz: ZoneInfo) -> tuple[str, str]:
    start = datetime(day.year, day.month, day.day, 0, 0, 0, tzinfo=tz)
    end = start + timedelta(days=1)
    return start.isoformat(), end.isoformat()


def _event_items(payload: dict[str, Any]) -> list[dict[str, Any]]:
    items = payload.get("items")
    if isinstance(items, list):
        return [item for item in items if isinstance(item, dict)]
    return []


def _email_items(payload: dict[str, Any]) -> list[dict[str, Any]]:
    for key in ("messages", "items"):
        items = payload.get(key)
        if isinstance(items, list):
            return [item for item in items if isinstance(item, dict)]
    return []


def _format_when(event: dict[str, Any]) -> str:
    start = event.get("start") or {}
    end = event.get("end") or {}
    if not isinstance(start, dict):
        start = {}
    if not isinstance(end, dict):
        end = {}

    if start.get("date") and not start.get("dateTime"):
        return "All day"

    start_raw = str(start.get("dateTime") or "")
    end_raw = str(end.get("dateTime") or "")
    start_dt = _parse_dt(start_raw)
    end_dt = _parse_dt(end_raw)
    if start_dt and end_dt:
        return f"{_fmt_time(start_dt)}–{_fmt_time(end_dt)}"
    if start_dt:
        return _fmt_time(start_dt)
    return start_raw or "Time TBA"


def _parse_dt(raw: str) -> datetime | None:
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def _fmt_time(value: datetime) -> str:
    local = value.astimezone(ZoneInfo(USER_TIMEZONE))
    return local.strftime("%I:%M %p").lstrip("0")


_RSVP_LABELS = {
    "accepted": "accepted",
    "declined": "declined",
    "tentative": "tentative",
    "needsaction": "awaiting reply",
}


def _attendee_entries(event: dict[str, Any]) -> list[tuple[str, str | None]]:
    """Return (email, responseStatus) pairs from a Google Calendar event."""
    attendees = event.get("attendees") or []
    if not isinstance(attendees, list):
        return []
    entries: list[tuple[str, str | None]] = []
    for item in attendees:
        if isinstance(item, dict):
            email = str(item.get("email") or "").strip()
            if not email:
                continue
            # Skip the organizer's self row when it adds no guest signal.
            if item.get("self") and item.get("organizer"):
                continue
            status = str(item.get("responseStatus") or "").strip().lower() or None
            entries.append((email, status))
        elif isinstance(item, str) and item.strip():
            entries.append((item.strip(), None))
    return entries


def _attendee_response_groups(event: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Return (declined_emails, tentative_emails)."""
    declined: list[str] = []
    tentative: list[str] = []
    for email, status in _attendee_entries(event):
        if status == "declined":
            declined.append(email)
        elif status == "tentative":
            tentative.append(email)
    return declined, tentative


def _format_attendees(event: dict[str, Any]) -> str:
    """Human-readable guest list with RSVP status when Google provides it."""
    parts: list[str] = []
    for email, status in _attendee_entries(event):
        if status and status in _RSVP_LABELS:
            parts.append(f"{email} ({_RSVP_LABELS[status]})")
        else:
            parts.append(email)
    return ", ".join(parts)


def _format_calendar_brief(
    day: date,
    events_payload: dict[str, Any],
    *,
    important_only: bool = False,
) -> str:
    label = _day_label(day)
    title = f"## Calendar — important — {label}" if important_only else f"## Calendar — {label}"
    events = _event_items(events_payload)
    lines = [title, ""]
    if not events:
        lines.append(
            "No important events matched." if important_only else "No events scheduled."
        )
        return "\n".join(lines)

    for event in events:
        summary = str(event.get("summary") or "(No title)").strip()
        when = _format_when(event)
        location = str(event.get("location") or "").strip()
        guests = _format_attendees(event)
        declined, tentative = _attendee_response_groups(event)
        lines.append(f"- **{when}** — {summary}")
        if location:
            lines.append(f"  - Where: {location}")
        if guests:
            lines.append(f"  - Guests: {guests}")
        if declined:
            lines.append(f"  - Declined: {', '.join(declined)}")
        if tentative:
            lines.append(f"  - Tentative: {', '.join(tentative)}")
    return "\n".join(lines)


def _extract_email_headers(message: dict[str, Any]) -> tuple[str, str]:
    """Best-effort subject/from from either flattened or Gmail raw payload shapes."""
    subject = str(message.get("subject") or "").strip()
    sender = str(message.get("from") or message.get("sender") or "").strip()
    if subject and sender:
        return subject, sender

    payload = message.get("payload")
    headers = []
    if isinstance(payload, dict):
        headers = payload.get("headers") or []
    elif isinstance(message.get("headers"), list):
        headers = message.get("headers") or []

    if isinstance(headers, list):
        for header in headers:
            if not isinstance(header, dict):
                continue
            name = str(header.get("name") or "").lower()
            value = str(header.get("value") or "").strip()
            if name == "subject" and not subject:
                subject = value
            elif name == "from" and not sender:
                sender = value

    if not subject:
        subject = str(message.get("snippet") or "(No subject)").strip()
    return subject, sender


def _format_gmail_brief(
    day: date,
    emails: list[dict[str, Any]],
    *,
    important_only: bool = False,
) -> str:
    label = _day_label(day)
    title = f"## Gmail — important — {label}" if important_only else f"## Gmail — {label}"
    lines = [title, ""]
    if not emails:
        lines.append(
            "No important inbox messages found for that day."
            if important_only
            else "No inbox messages found for that day."
        )
        return "\n".join(lines)
    for item in emails[:10]:
        subject, sender = _extract_email_headers(item)
        if sender:
            lines.append(f"- **{subject}** — {sender}")
        else:
            lines.append(f"- **{subject}**")
    return "\n".join(lines)


def _format_summary_brief(
    day: date,
    events_payload: dict[str, Any],
    emails: list[dict[str, Any]],
    *,
    important_only: bool = False,
) -> str:
    label = _day_label(day)
    heading = f"# Important day summary — {label}" if important_only else f"# Day summary — {label}"
    return "\n".join(
        [
            heading,
            "",
            _format_calendar_brief(day, events_payload, important_only=important_only),
            "",
            _format_gmail_brief(day, emails, important_only=important_only),
        ]
    )


def _day_label(day: date) -> str:
    local_today = datetime.now(ZoneInfo(USER_TIMEZONE)).date()
    if day == local_today:
        return f"Today ({day.isoformat()})"
    if day == local_today + timedelta(days=1):
        return f"Tomorrow ({day.isoformat()})"
    if day == local_today - timedelta(days=1):
        return f"Yesterday ({day.isoformat()})"
    return day.isoformat()
