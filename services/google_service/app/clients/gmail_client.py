"""Thin wrapper around the Gmail API client library."""

from __future__ import annotations

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any
import base64

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.config import get_settings


def build_gmail_service(credentials: Credentials):
    """Create a Gmail API service resource."""
    return build(
        "gmail",
        "v1",
        credentials=credentials,
        cache_discovery=False,
    )


def search_messages(
    credentials: Credentials,
    *,
    query: str | None = None,
    max_results: int = 20,
    page_token: str | None = None,
    label_ids: list[str] | None = None,
) -> dict[str, Any]:
    service = build_gmail_service(credentials)
    request_kwargs: dict[str, Any] = {
        "userId": "me",
        "maxResults": max_results,
    }
    if query:
        request_kwargs["q"] = query
    if page_token:
        request_kwargs["pageToken"] = page_token
    if label_ids:
        request_kwargs["labelIds"] = label_ids
    return service.users().messages().list(**request_kwargs).execute()


def get_message(credentials: Credentials, message_id: str, format: str = "full") -> dict[str, Any]:
    service = build_gmail_service(credentials)
    return (
        service.users()
        .messages()
        .get(userId="me", id=message_id, format=format)
        .execute()
    )


def get_thread(credentials: Credentials, thread_id: str, format: str = "full") -> dict[str, Any]:
    service = build_gmail_service(credentials)
    return service.users().threads().get(userId="me", id=thread_id, format=format).execute()


def create_draft(
    credentials: Credentials,
    *,
    to: list[str],
    subject: str,
    body: str,
    html_body: str | None = None,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
    thread_id: str | None = None,
) -> dict[str, Any]:
    service = build_gmail_service(credentials)
    raw = _encode_message(
        to=to, subject=subject, body=body, html_body=html_body, cc=cc, bcc=bcc
    )
    draft_body: dict[str, Any] = {"message": {"raw": raw}}
    if thread_id:
        draft_body["message"]["threadId"] = thread_id
    return service.users().drafts().create(userId="me", body=draft_body).execute()


def update_draft(
    credentials: Credentials,
    draft_id: str,
    *,
    to: list[str],
    subject: str,
    body: str,
    html_body: str | None = None,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
    thread_id: str | None = None,
) -> dict[str, Any]:
    service = build_gmail_service(credentials)
    raw = _encode_message(
        to=to, subject=subject, body=body, html_body=html_body, cc=cc, bcc=bcc
    )
    draft_body: dict[str, Any] = {"id": draft_id, "message": {"raw": raw}}
    if thread_id:
        draft_body["message"]["threadId"] = thread_id
    return service.users().drafts().update(userId="me", id=draft_id, body=draft_body).execute()


def send_message(
    credentials: Credentials,
    *,
    to: list[str],
    subject: str,
    body: str,
    html_body: str | None = None,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
    thread_id: str | None = None,
    draft_id: str | None = None,
) -> dict[str, Any]:
    """
    Send a new message or an existing draft.

    Gmail does not allow rewriting historical sent/received message bodies;
    sending always creates a new outbound message (or sends a draft).
    """
    service = build_gmail_service(credentials)
    if draft_id:
        return service.users().drafts().send(userId="me", body={"id": draft_id}).execute()

    raw = _encode_message(
        to=to, subject=subject, body=body, html_body=html_body, cc=cc, bcc=bcc
    )
    message_body: dict[str, Any] = {"raw": raw}
    if thread_id:
        message_body["threadId"] = thread_id
    return service.users().messages().send(userId="me", body=message_body).execute()


def modify_labels(
    credentials: Credentials,
    message_id: str,
    *,
    add_label_ids: list[str] | None = None,
    remove_label_ids: list[str] | None = None,
) -> dict[str, Any]:
    """Apply label changes (read/unread, archive, custom labels)."""
    service = build_gmail_service(credentials)
    body = {
        "addLabelIds": add_label_ids or [],
        "removeLabelIds": remove_label_ids or [],
    }
    return service.users().messages().modify(userId="me", id=message_id, body=body).execute()


def trash_message(credentials: Credentials, message_id: str) -> dict[str, Any]:
    service = build_gmail_service(credentials)
    return service.users().messages().trash(userId="me", id=message_id).execute()


def delete_draft(credentials: Credentials, draft_id: str) -> None:
    service = build_gmail_service(credentials)
    service.users().drafts().delete(userId="me", id=draft_id).execute()


def _encode_message(
    *,
    to: list[str],
    subject: str,
    body: str,
    html_body: str | None = None,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
) -> str:
    if html_body:
        message: MIMEMultipart | MIMEText = MIMEMultipart("alternative")
        message.attach(MIMEText(body, "plain", "utf-8"))
        message.attach(MIMEText(html_body, "html", "utf-8"))
    else:
        message = MIMEText(body, "plain", "utf-8")

    message["to"] = ", ".join(to)
    message["subject"] = subject
    if cc:
        message["cc"] = ", ".join(cc)
    if bcc:
        message["bcc"] = ", ".join(bcc)
    # Timeout config is owned by callers; keep encoding pure.
    _ = get_settings()
    return base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
