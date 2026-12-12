"""Google OAuth 2.0 authorization and token refresh."""

from __future__ import annotations

import logging
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.models.credentials import OAuthState
from app.services.credential_store import (
    CredentialNotFoundError,
    connection_status,
    delete_credentials,
    find_credential_by_email,
    get_credential_optional,
    get_decrypted_tokens,
    upsert_credentials,
)

logger = logging.getLogger(__name__)

GOOGLE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://www.googleapis.com/oauth2/v2/userinfo"
GOOGLE_REVOKE_ENDPOINT = "https://oauth2.googleapis.com/revoke"


class OAuthConfigurationError(RuntimeError):
    """Raised when OAuth client settings are missing."""


class OAuthStateError(ValueError):
    """Raised when the OAuth state parameter is invalid or expired."""


class OAuthAccountConflictError(ValueError):
    """Raised when Google account linking conflicts with an existing connection."""


def _require_oauth_config(settings: Settings) -> None:
    if not settings.google_oauth_client_id or not settings.google_oauth_client_secret:
        raise OAuthConfigurationError(
            "GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET must be configured"
        )
    if not settings.credentials_encryption_key:
        raise OAuthConfigurationError("CREDENTIALS_ENCRYPTION_KEY must be configured")


def create_authorization_url(db: Session, user_id: str, settings: Settings | None = None) -> dict:
    """
    Create a Google consent URL and persist CSRF state tied to user_id.

    Returns a JSON-serializable dict with authorization_url and state.
    """
    settings = settings or get_settings()
    _require_oauth_config(settings)

    state = secrets.token_urlsafe(32)
    db.add(OAuthState(state=state, user_id=user_id))
    db.commit()

    query = urlencode(
        {
            "client_id": settings.google_oauth_client_id,
            "redirect_uri": settings.google_oauth_redirect_uri,
            "response_type": "code",
            "scope": " ".join(settings.oauth_scope_list),
            "access_type": "offline",
            "include_granted_scopes": "true",
            "prompt": "consent",
            "state": state,
        }
    )
    return {
        "authorization_url": f"{GOOGLE_AUTH_ENDPOINT}?{query}",
        "state": state,
        "user_id": user_id,
    }


def _consume_state(db: Session, state: str, settings: Settings) -> str:
    record = db.scalar(select(OAuthState).where(OAuthState.state == state))
    if record is None:
        raise OAuthStateError("Invalid OAuth state")

    created_at = record.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    age = datetime.now(timezone.utc) - created_at
    user_id = record.user_id
    db.delete(record)
    db.commit()

    if age > timedelta(seconds=settings.oauth_state_ttl_seconds):
        raise OAuthStateError("OAuth state expired")
    return user_id


def _cleanup_expired_states(db: Session, settings: Settings) -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=settings.oauth_state_ttl_seconds)
    db.execute(delete(OAuthState).where(OAuthState.created_at < cutoff))
    db.commit()


async def exchange_code_and_store(
    db: Session,
    *,
    code: str,
    state: str,
    settings: Settings | None = None,
) -> dict:
    """Exchange an authorization code for tokens and store them encrypted."""
    settings = settings or get_settings()
    _require_oauth_config(settings)
    _cleanup_expired_states(db, settings)
    user_id = _consume_state(db, state, settings)

    async with httpx.AsyncClient(timeout=settings.google_api_timeout_seconds) as client:
        token_response = await client.post(
            GOOGLE_TOKEN_ENDPOINT,
            data={
                "code": code,
                "client_id": settings.google_oauth_client_id,
                "client_secret": settings.google_oauth_client_secret,
                "redirect_uri": settings.google_oauth_redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        token_response.raise_for_status()
        token_payload = token_response.json()

        access_token = token_payload["access_token"]
        refresh_token = token_payload.get("refresh_token")
        expires_in = token_payload.get("expires_in")
        scope_string = token_payload.get("scope", " ".join(settings.oauth_scope_list))
        token_expiry = (
            datetime.now(timezone.utc) + timedelta(seconds=int(expires_in))
            if expires_in
            else None
        )

        userinfo_response = await client.get(
            GOOGLE_USERINFO_ENDPOINT,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        userinfo_response.raise_for_status()
        userinfo = userinfo_response.json()
        google_email = userinfo.get("email")
        google_name = (userinfo.get("name") or userinfo.get("given_name") or "").strip() or None

    email = (google_email or "").strip().lower()
    if not email:
        raise OAuthStateError("missing_google_email")

    provisional_user_id = user_id
    # Canonical identity is Google email (no separate username / workspace id).
    upsert_credentials(
        db,
        user_id=email,
        access_token=access_token,
        refresh_token=refresh_token,
        token_expiry=token_expiry,
        scopes=scope_string.split(),
        google_email=email,
        google_name=google_name,
        settings=settings,
    )
    # Temporary mirror for extension handshake while the client still uses a pending-* id.
    if provisional_user_id and provisional_user_id.lower() != email:
        upsert_credentials(
            db,
            user_id=provisional_user_id,
            access_token=access_token,
            refresh_token=refresh_token,
            token_expiry=token_expiry,
            scopes=scope_string.split(),
            google_email=email,
            google_name=google_name,
            settings=settings,
        )
    logger.info("Stored Google credentials for user_id=%s email=%s", email, email)
    return connection_status(db, email)


def get_status(db: Session, user_id: str) -> dict:
    """Return connection status without exposing tokens."""
    status = connection_status(db, user_id)
    if status.get("connected") and not status.get("google_name"):
        try:
            _backfill_google_profile(db, user_id)
            status = connection_status(db, user_id)
        except Exception:  # noqa: BLE001 - status should still return without name
            logger.debug("Could not backfill Google profile name for user_id=%s", user_id)
    return status


def _backfill_google_profile(db: Session, user_id: str, settings: Settings | None = None) -> None:
    """Fetch Google userinfo once to fill missing display name for existing connections."""
    settings = settings or get_settings()
    credential_row, access_token, _refresh = get_decrypted_tokens(db, user_id, settings)
    with httpx.Client(timeout=settings.google_api_timeout_seconds) as client:
        response = client.get(
            GOOGLE_USERINFO_ENDPOINT,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        response.raise_for_status()
        userinfo = response.json()
    google_name = (userinfo.get("name") or userinfo.get("given_name") or "").strip() or None
    google_email = userinfo.get("email") or credential_row.google_email
    if not google_name and not google_email:
        return
    upsert_credentials(
        db,
        user_id=user_id,
        access_token=access_token,
        refresh_token=_refresh,
        token_expiry=credential_row.token_expiry,
        scopes=credential_row.scopes.split(),
        google_email=google_email,
        google_name=google_name,
        settings=settings,
    )


async def disconnect(db: Session, user_id: str, settings: Settings | None = None) -> dict:
    """Revoke the refresh/access token when possible and delete local credentials."""
    settings = settings or get_settings()
    try:
        _, access_token, refresh_token = get_decrypted_tokens(db, user_id, settings)
        token_to_revoke = refresh_token or access_token
        async with httpx.AsyncClient(timeout=settings.google_api_timeout_seconds) as client:
            await client.post(GOOGLE_REVOKE_ENDPOINT, data={"token": token_to_revoke})
    except CredentialNotFoundError:
        return {"user_id": user_id, "connected": False, "detail": "already_disconnected"}
    except Exception:  # noqa: BLE001 - still delete local secrets if revoke fails
        logger.warning("Google token revoke failed for user_id=%s; deleting local credentials", user_id)

    delete_credentials(db, user_id)
    return {"user_id": user_id, "connected": False}


def build_user_credentials(db: Session, user_id: str, settings: Settings | None = None) -> Credentials:
    """
    Build google-auth Credentials for a user, refreshing the access token if needed.

    Refreshed tokens are written back to the encrypted store.
    """
    settings = settings or get_settings()
    _require_oauth_config(settings)
    credential_row, access_token, refresh_token = get_decrypted_tokens(db, user_id, settings)

    credentials = Credentials(
        token=access_token,
        refresh_token=refresh_token,
        token_uri=GOOGLE_TOKEN_ENDPOINT,
        client_id=settings.google_oauth_client_id,
        client_secret=settings.google_oauth_client_secret,
        scopes=credential_row.scopes.split(),
    )
    if credential_row.token_expiry:
        credentials.expiry = credential_row.token_expiry.replace(tzinfo=None)

    if not credentials.valid:
        if not credentials.refresh_token:
            raise CredentialNotFoundError("Access token expired and no refresh token is stored")
        credentials.refresh(Request())
        expiry = credentials.expiry.replace(tzinfo=timezone.utc) if credentials.expiry else None
        upsert_credentials(
            db,
            user_id=user_id,
            access_token=credentials.token,
            refresh_token=credentials.refresh_token,
            token_expiry=expiry,
            scopes=credentials.scopes or credential_row.scopes.split(),
            google_email=credential_row.google_email,
            google_name=credential_row.google_name,
            settings=settings,
        )

    return credentials
