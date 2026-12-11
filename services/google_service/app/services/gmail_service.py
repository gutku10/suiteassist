"""Gmail business operations for a connected user."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.clients import gmail_client
from app.schemas.gmail import ComposeEmailRequest, ModifyLabelsRequest, SendEmailRequest
from app.services.oauth_service import build_user_credentials


def search_emails(
    db: Session,
    user_id: str,
    *,
    query: str | None = None,
    max_results: int = 20,
    page_token: str | None = None,
    label_ids: list[str] | None = None,
) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.search_messages(
        credentials,
        query=query,
        max_results=max_results,
        page_token=page_token,
        label_ids=label_ids,
    )


def get_email(db: Session, user_id: str, message_id: str) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.get_message(credentials, message_id)


def get_email_thread(db: Session, user_id: str, thread_id: str) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.get_thread(credentials, thread_id)


def create_draft(db: Session, user_id: str, payload: ComposeEmailRequest) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.create_draft(
        credentials,
        to=payload.to,
        subject=payload.subject,
        body=payload.body,
        html_body=payload.html_body,
        cc=payload.cc,
        bcc=payload.bcc,
        thread_id=payload.thread_id,
    )


def update_draft(
    db: Session,
    user_id: str,
    draft_id: str,
    payload: ComposeEmailRequest,
) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.update_draft(
        credentials,
        draft_id,
        to=payload.to,
        subject=payload.subject,
        body=payload.body,
        html_body=payload.html_body,
        cc=payload.cc,
        bcc=payload.bcc,
        thread_id=payload.thread_id,
    )


def send_email(db: Session, user_id: str, payload: SendEmailRequest) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.send_message(
        credentials,
        to=payload.to,
        subject=payload.subject,
        body=payload.body,
        html_body=payload.html_body,
        cc=payload.cc,
        bcc=payload.bcc,
        thread_id=payload.thread_id,
        draft_id=payload.draft_id,
    )


def modify_email_labels(
    db: Session,
    user_id: str,
    message_id: str,
    payload: ModifyLabelsRequest,
) -> dict[str, Any]:
    """
    Update labels / read state / archive.

    Intentionally does not alter message body content of existing mail.
    """
    add_label_ids = list(payload.add_label_ids or [])
    remove_label_ids = list(payload.remove_label_ids or [])

    if payload.mark_as_read:
        remove_label_ids.append("UNREAD")
    if payload.mark_as_unread:
        add_label_ids.append("UNREAD")
    if payload.archive:
        remove_label_ids.append("INBOX")

    credentials = build_user_credentials(db, user_id)
    return gmail_client.modify_labels(
        credentials,
        message_id,
        add_label_ids=sorted(set(add_label_ids)),
        remove_label_ids=sorted(set(remove_label_ids)),
    )


def trash_email(db: Session, user_id: str, message_id: str) -> dict[str, Any]:
    credentials = build_user_credentials(db, user_id)
    return gmail_client.trash_message(credentials, message_id)


def delete_draft(db: Session, user_id: str, draft_id: str) -> dict[str, str]:
    credentials = build_user_credentials(db, user_id)
    gmail_client.delete_draft(credentials, draft_id)
    return {"status": "deleted", "draft_id": draft_id}
