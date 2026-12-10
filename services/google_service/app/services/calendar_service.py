"""Google Calendar business operations for a connected user."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.clients import calendar_client
from app.schemas.calendar import CalendarEventRequest, FreeBusyRequest
from app.services.oauth_service import build_user_credentials


def _event_body(payload: CalendarEventRequest) -> dict[str, Any]:
    body: dict[str, Any] = {
        "summary": payload.summary,
        "start": payload.start.model_dump(by_alias=True, exclude_none=True),
        "end": payload.end.model_dump(by_alias=True, exclude_none=True),
    }
    if payload.description is not None:
        body["description"] = payload.description
    if payload.location is not None:
        body["location"] = payload.location
    if payload.attendees is not None:
        body["attendees"] = payload.attendees
    if payload.reminders is not None:
        body["reminders"] = payload.reminders
    return body


def list_events(
    db: Session,
    user_id: str,
    *,
    calendar_id: str = "primary",
    time_min: str | None = None,
    time_max: str | None = None,
    max_results: int = 50,
    page_token: str | None = None,
    query: str | None = None,
) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return calendar_client.list_events(
        credentials,
        calendar_id=calendar_id,
        time_min=time_min,
        time_max=time_max,
        max_results=max_results,
        page_token=page_token,
        query=query,
    )


def get_event(
    db: Session,
    user_id: str,
    event_id: str,
    *,
    calendar_id: str = "primary",
) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return calendar_client.get_event(credentials, event_id, calendar_id=calendar_id)


def create_event(
    db: Session,
    user_id: str,
    payload: CalendarEventRequest,
    *,
    calendar_id: str = "primary",
) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return calendar_client.create_event(
        credentials,
        _event_body(payload),
        calendar_id=calendar_id,
    )


def update_event(
    db: Session,
    user_id: str,
    event_id: str,
    payload: CalendarEventRequest,
    *,
    calendar_id: str = "primary",
) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return calendar_client.update_event(
        credentials,
        event_id,
        _event_body(payload),
        calendar_id=calendar_id,
    )


def delete_event(
    db: Session,
    user_id: str,
    event_id: str,
    *,
    calendar_id: str = "primary",
) -> dict[str, str]:
    credentials = build_user_credentials(db, user_id)
    calendar_client.delete_event(credentials, event_id, calendar_id=calendar_id)
    return {"status": "deleted", "event_id": event_id}


def check_availability(db: Session, user_id: str, payload: FreeBusyRequest) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return calendar_client.query_freebusy(
        credentials,
        time_min=payload.time_min,
        time_max=payload.time_max,
        calendar_ids=payload.calendar_ids,
    )
