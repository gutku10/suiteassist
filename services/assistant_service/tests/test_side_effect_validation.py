"""Server-side validation for approval-gated side effects."""

import pytest

from app.services.side_effect_validation import (
    SideEffectValidationError,
    require_action_type,
    validate_create_event,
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


def test_validate_create_event_rejects_bad_attendee():
    with pytest.raises(SideEffectValidationError):
        validate_create_event(
            summary="Sync",
            start_date_time="2026-12-12T16:00:00+05:30",
            end_date_time="2026-12-12T16:30:00+05:30",
            attendees="not-an-email",
        )
