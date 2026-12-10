"""Google Calendar CRUD HTTP endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.calendar import CalendarEventRequest, FreeBusyRequest
from app.services import calendar_service
from app.services.credential_store import CredentialNotFoundError

router = APIRouter(prefix="/api/v1/calendar", tags=["calendar"])


def _handle_google_errors(exc: Exception) -> HTTPException:
    if isinstance(exc, CredentialNotFoundError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Google account is not connected for this user",
        )
    return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))


@router.get("/events")
def list_events(
    calendar_id: str = "primary",
    time_min: str | None = None,
    time_max: str | None = None,
    max_results: int = Query(default=50, ge=1, le=250),
    page_token: str | None = None,
    query: str | None = None,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return calendar_service.list_events(
            db,
            user_id,
            calendar_id=calendar_id,
            time_min=time_min,
            time_max=time_max,
            max_results=max_results,
            page_token=page_token,
            query=query,
        )
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.get("/events/{event_id}")
def get_event(
    event_id: str,
    calendar_id: str = "primary",
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return calendar_service.get_event(db, user_id, event_id, calendar_id=calendar_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.post("/events", status_code=status.HTTP_201_CREATED)
def create_event(
    payload: CalendarEventRequest,
    calendar_id: str = "primary",
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return calendar_service.create_event(db, user_id, payload, calendar_id=calendar_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.patch("/events/{event_id}")
def update_event(
    event_id: str,
    payload: CalendarEventRequest,
    calendar_id: str = "primary",
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return calendar_service.update_event(
            db,
            user_id,
            event_id,
            payload,
            calendar_id=calendar_id,
        )
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.delete("/events/{event_id}")
def delete_event(
    event_id: str,
    calendar_id: str = "primary",
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return calendar_service.delete_event(db, user_id, event_id, calendar_id=calendar_id)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc


@router.post("/freebusy")
def freebusy(
    payload: FreeBusyRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        return calendar_service.check_availability(db, user_id, payload)
    except Exception as exc:  # noqa: BLE001
        raise _handle_google_errors(exc) from exc
