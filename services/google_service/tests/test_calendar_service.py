"""Calendar service tests with Google client mocked."""

from app.schemas.calendar import CalendarEventRequest, EventDateTime
from app.services import calendar_service


def test_create_event_builds_google_body(monkeypatch):
    captured = {}

    monkeypatch.setattr(calendar_service, "build_user_credentials", lambda db, user_id: object())

    def fake_create(credentials, event_body, *, calendar_id="primary"):
        captured["body"] = event_body
        captured["calendar_id"] = calendar_id
        return {"id": "evt-1", **event_body}

    monkeypatch.setattr(calendar_service.calendar_client, "create_event", fake_create)

    payload = CalendarEventRequest(
        summary="Sync",
        description="Discuss roadmap",
        start=EventDateTime(dateTime="2026-03-11T10:00:00Z"),
        end=EventDateTime(dateTime="2026-03-11T11:00:00Z"),
    )
    result = calendar_service.create_event(None, "user-1", payload)

    assert result["id"] == "evt-1"
    assert captured["body"]["summary"] == "Sync"
    assert captured["body"]["start"]["dateTime"] == "2026-03-11T10:00:00Z"
    assert captured["calendar_id"] == "primary"
