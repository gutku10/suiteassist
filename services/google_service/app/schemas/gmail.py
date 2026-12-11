"""Pydantic schemas for Gmail endpoints."""

from pydantic import BaseModel, EmailStr, Field


class GmailSearchParams(BaseModel):
    query: str | None = None
    max_results: int = Field(default=20, ge=1, le=100)
    page_token: str | None = None
    label_ids: list[str] | None = None


class ComposeEmailRequest(BaseModel):
    to: list[EmailStr] = Field(min_length=1)
    subject: str
    body: str
    html_body: str | None = None
    cc: list[EmailStr] | None = None
    bcc: list[EmailStr] | None = None
    thread_id: str | None = None


class SendEmailRequest(ComposeEmailRequest):
    draft_id: str | None = None


class ModifyLabelsRequest(BaseModel):
    add_label_ids: list[str] | None = None
    remove_label_ids: list[str] | None = None
    mark_as_read: bool | None = None
    mark_as_unread: bool | None = None
    archive: bool | None = None


class UpdateDraftRequest(ComposeEmailRequest):
    pass
