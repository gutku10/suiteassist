from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field


class BriefingSettingsUpdate(BaseModel):
    timezone: str | None = None
    enabled: bool | None = None
    send_to_email: str | None = None


class BriefingSettingsResponse(BaseModel):
    user_id: str
    timezone: str
    enabled: bool
    send_to_email: str | None
    created_at: datetime
    updated_at: datetime


class RunBriefingRequest(BaseModel):
    force: bool = False


class BriefingResponse(BaseModel):
    id: int
    user_id: str
    run_date: date
    subject: str
    body: str
    email_message_id: str | None
    payload: dict[str, Any] | None = None
    created_at: datetime


class JobExecutionResponse(BaseModel):
    id: int
    job_name: str
    user_id: str
    run_date: date
    status: str
    error: str | None
    created_at: datetime
    finished_at: datetime | None


class RunBriefingResponse(BaseModel):
    status: str
    run_date: str | None = None
    briefing_id: int | None = None
    subject: str | None = None
    recipient: str | None = None
    email_message_id: str | None = None
    reason: str | None = None
    detail: str | None = None
