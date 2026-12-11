"""Thin wrapper around the Google Calendar API client library."""

from __future__ import annotations

from typing import Any

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


def build_calendar_service(credentials: Credentials):
    """Create a Calendar API service resource."""
    return build(
        "calendar",
        "v3",
        credentials=credentials,
        cache_discovery=False,
    )


def list_events(
    credentials: Credentials,
    *,
    calendar_id: str = "primary",
    time_min: str | None = None,
    time_max: str | None = None,
    max_results: int = 50,
    page_token: str | None = None,
    query: str | None = None,
    single_events: bool = True,
    order_by: str = "startTime",
) -> dict[str, Any]:
    service = build_calendar_service(credentials)
    request_kwargs: dict[str, Any] = {
        "calendarId": calendar_id,
        "maxResults": max_results,
        "singleEvents": single_events,
        "orderBy": order_by,
    }
    if time_min:
        request_kwargs["timeMin"] = time_min
    if time_max:
        request_kwargs["timeMax"] = time_max
    if page_token:
        request_kwargs["pageToken"] = page_token
    if query:
        request_kwargs["q"] = query
    return service.events().list(**request_kwargs).execute()


def get_event(
    credentials: Credentials,
    event_id: str,
    *,
    calendar_id: str = "primary",
) -> dict[str, Any]:
    service = build_calendar_service(credentials)
    return service.events().get(calendarId=calendar_id, eventId=event_id).execute()


def create_event(
    credentials: Credentials,
    event_body: dict[str, Any],
    *,
    calendar_id: str = "primary",
    send_updates: str = "all",
) -> dict[str, Any]:
    """Create an event. send_updates=all emails invites to attendees."""
    service = build_calendar_service(credentials)
    return (
        service.events()
        .insert(calendarId=calendar_id, body=event_body, sendUpdates=send_updates)
        .execute()
    )


def update_event(
    credentials: Credentials,
    event_id: str,
    event_body: dict[str, Any],
    *,
    calendar_id: str = "primary",
    send_updates: str = "all",
) -> dict[str, Any]:
    """Patch an event. send_updates=all notifies attendees of changes."""
    service = build_calendar_service(credentials)
    return (
        service.events()
        .patch(
            calendarId=calendar_id,
            eventId=event_id,
            body=event_body,
            sendUpdates=send_updates,
        )
        .execute()
    )


def delete_event(
    credentials: Credentials,
    event_id: str,
    *,
    calendar_id: str = "primary",
) -> None:
    service = build_calendar_service(credentials)
    service.events().delete(calendarId=calendar_id, eventId=event_id).execute()


def query_freebusy(
    credentials: Credentials,
    *,
    time_min: str,
    time_max: str,
    calendar_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Return free/busy information for the given calendars."""
    service = build_calendar_service(credentials)
    ids = calendar_ids or ["primary"]
    body = {
        "timeMin": time_min,
        "timeMax": time_max,
        "items": [{"id": calendar_id} for calendar_id in ids],
    }
    return service.freebusy().query(body=body).execute()
