"""Gmail CRUD HTTP endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.gmail import ComposeEmailRequest, ModifyLabelsRequest, SendEmailRequest, UpdateDraftRequest
from app.services import gmail_service
from app.services.credential_store import CredentialNotFoundError

router = APIRouter(prefix="/api/v1/gmail", tags=["gmail"])


def _handle_google_errors(exc: Exception) -> HTTPException:
    if isinstance(exc, CredentialNotFoundError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Google account is not connected for this user",
        )
    return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.get("/messages")
def list_messages(
    query: str | None = None,
    max_results: int = Query(default=20, ge=1, le=100),
    page_token: str | None = None,
    label_ids: list[str] | None = Query(default=None),
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.search_emails(
            db,
            user_id,
            query=query,
            max_results=max_results,
            page_token=page_token,
            label_ids=label_ids,
        )
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.get("/messages/{message_id}")
def get_message(
    message_id: str,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.get_email(db, user_id, message_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.get("/threads/{thread_id}")
def get_thread(
    thread_id: str,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.get_email_thread(db, user_id, thread_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.post("/drafts", status_code=status.HTTP_201_CREATED)
def create_draft(
    payload: ComposeEmailRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.create_draft(db, user_id, payload)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.put("/drafts/{draft_id}")
def update_draft(
    draft_id: str,
    payload: UpdateDraftRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.update_draft(db, user_id, draft_id, payload)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.delete("/drafts/{draft_id}")
def delete_draft(
    draft_id: str,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.delete_draft(db, user_id, draft_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.post("/messages/send", status_code=status.HTTP_201_CREATED)
def send_message(
    payload: SendEmailRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.send_email(db, user_id, payload)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.post("/messages/{message_id}/labels")
def modify_labels(
    message_id: str,
    payload: ModifyLabelsRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.modify_email_labels(db, user_id, message_id, payload)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.post("/messages/{message_id}/trash")
def trash_message(
    message_id: str,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return gmail_service.trash_email(db, user_id, message_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc
