"""Server-side validation for approval-gated side effects."""

import pytest

from app.services.side_effect_validation import (
    SideEffectValidationError,
    normalize_event_datetime,
    require_action_type,
    validate_create_event,
    validate_event_id,
    validate_message_id,
    validate_send_email,
)


def test_validate_send_email_accepts_valid_payload():
    payload = validate_send_email(to="a@example.com", subject="Hi", body="Hello")
    assert payload == {"to": ["a@example.com"], "subject": "Hi", "body": "Hello"}


def test_validate_send_email_rejects_bad_recipient():
    with pytest.raises(SideEffectValidationError):
        validate_send_email(to="not-an-email", subject="Hi", body="Hello")


def test_validate_message_id_rejects_whitespace():
    with pytest.raises(SideEffectValidationError):
        validate_message_id("bad id")


def test_require_action_type_rejects_unknown():
    with pytest.raises(SideEffectValidationError):
        require_action_type("run_shell")


def test_validate_create_event_includes_attendees():
    event = validate_create_event(
        summary="SuiteAssist sync",
        start_date_time="2026-12-12T16:00:00+05:30",
        end_date_time="2026-12-12T16:30:00+05:30",
        location="SuiteAssist",
        attendees="utkrishtagrawal@gmail.com, other@example.com",
    )
    assert event["summary"] == "SuiteAssist sync"
    assert event["attendees"] == [
        {"email": "utkrishtagrawal@gmail.com"},
        {"email": "other@example.com"},
    ]
    assert event["start"]["timeZone"] == "Asia/Kolkata"
    assert event["start"]["dateTime"] == "2026-12-12T16:00:00+05:30"


def test_normalize_keeps_ten_pm_wall_clock_not_utc_conversion():
    # Model mistake: 10 PM IST → 16:30 UTC, then wrongly labeled +05:30.
    # We keep the spoken local digits only when the model passes 22:00.
    assert normalize_event_datetime("2026-12-12T22:00:00") == "2026-12-12T22:00:00+05:30"
    assert normalize_event_datetime("2026-12-12T22:00:00Z") == "2026-12-12T22:00:00+05:30"
    assert (
        normalize_event_datetime("2026-12-12T22:00:00+00:00") == "2026-12-12T22:00:00+05:30"
    )


def test_validate_create_event_ten_pm_local():
    event = validate_create_event(
        summary="Evening sync",
        start_date_time="2026-12-12T22:00:00",
        end_date_time="2026-12-12T22:30:00",
        attendees="guest@example.com",
    )
    assert event["start"]["dateTime"] == "2026-12-12T22:00:00+05:30"
    assert event["end"]["dateTime"] == "2026-12-12T22:30:00+05:30"


def test_validate_create_event_rejects_bad_attendee():
    with pytest.raises(SideEffectValidationError):
        validate_create_event(
            summary="Sync",
            start_date_time="2026-12-12T16:00:00+05:30",
            end_date_time="2026-12-12T16:30:00+05:30",
            attendees="not-an-email",
        )


def test_validate_event_id_accepts_google_style_id():
    assert validate_event_id("abcdefghijklmnopqrstuvwxyz") == "abcdefghijklmnopqrstuvwxyz"


def test_validate_event_id_rejects_time_range_label():
    with pytest.raises(SideEffectValidationError, match="create"):
        validate_event_id("7:00 PM–7:30 PM")


def test_validate_event_id_rejects_spaces():
    with pytest.raises(SideEffectValidationError):
        validate_event_id("not a real id")
