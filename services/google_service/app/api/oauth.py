"""OAuth endpoints for connecting a user's Google account."""

from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.config import get_settings
from app.db import get_db
from app.services import oauth_service
from app.services.oauth_service import (
    OAuthAccountConflictError,
    OAuthConfigurationError,
    OAuthStateError,
)

router = APIRouter(prefix="/api/v1/oauth", tags=["oauth"])


@router.get("/authorize")
def authorize(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    """Start the Google OAuth consent flow for the given user."""
    try:
        return oauth_service.create_authorization_url(db, user_id)
    except OAuthConfigurationError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc


@router.get("/callback")
async def callback(
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    """Handle Google's redirect, store tokens, then redirect to the frontend."""
    settings = get_settings()
    if error:
        return RedirectResponse(
            url=f"{settings.oauth_failure_redirect_url}?error={error}",
            status_code=status.HTTP_302_FOUND,
        )
    if not code or not state:
        return RedirectResponse(
            url=f"{settings.oauth_failure_redirect_url}?error=missing_code_or_state",
            status_code=status.HTTP_302_FOUND,
        )

    try:
        status_payload = await oauth_service.exchange_code_and_store(db, code=code, state=state)
        email = quote(str(status_payload.get("google_email") or ""), safe="")
        return RedirectResponse(
            url=f"{settings.oauth_success_redirect_url}?connected=1&email={email}",
            status_code=status.HTTP_302_FOUND,
        )
    except OAuthAccountConflictError as exc:
        return RedirectResponse(
            url=f"{settings.oauth_failure_redirect_url}?error={exc}",
            status_code=status.HTTP_302_FOUND,
        )
    except OAuthStateError as exc:
        return RedirectResponse(
            url=f"{settings.oauth_failure_redirect_url}?error={exc}",
            status_code=status.HTTP_302_FOUND,
        )
    except OAuthConfigurationError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        return RedirectResponse(
            url=f"{settings.oauth_failure_redirect_url}?error=token_exchange_failed",
            status_code=status.HTTP_302_FOUND,
        )


@router.get("/status")
def status_endpoint(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    """Return whether the user has connected Google (never returns tokens)."""
    return oauth_service.get_status(db, user_id)


@router.delete("/disconnect")
async def disconnect(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    """Revoke Google access when possible and delete stored credentials."""
    return await oauth_service.disconnect(db, user_id)
