"""Pydantic schemas for Calendar endpoints."""

from typing import Any

from pydantic import BaseModel, Field


class EventDateTime(BaseModel):
    date_time: str | None = Field(default=None, alias="dateTime")
    date: str | None = None
    time_zone: str | None = Field(default=None, alias="timeZone")

    model_config = {"populate_by_name": True}


class CalendarEventRequest(BaseModel):
    summary: str
    description: str | None = None
    location: str | None = None
    start: EventDateTime
    end: EventDateTime
    attendees: list[dict[str, Any]] | None = None
    reminders: dict[str, Any] | None = None


class FreeBusyRequest(BaseModel):
    time_min: str
    time_max: str
    calendar_ids: list[str] | None = None
