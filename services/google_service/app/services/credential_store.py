"""Persist and retrieve encrypted Google OAuth credentials."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.models.credentials import GoogleCredential
from app.services.token_crypto import decrypt_token, encrypt_token


class CredentialNotFoundError(LookupError):
    """Raised when a user has no stored Google credentials."""


def upsert_credentials(
    db: Session,
    *,
    user_id: str,
    access_token: str,
    refresh_token: str | None,
    token_expiry: datetime | None,
    scopes: list[str],
    google_email: str | None,
    google_name: str | None = None,
    settings: Settings | None = None,
) -> GoogleCredential:
    """Create or update encrypted credentials for a user."""
    settings = settings or get_settings()
    credential = db.scalar(select(GoogleCredential).where(GoogleCredential.user_id == user_id))
    encrypted_access = encrypt_token(access_token, settings)
    encrypted_refresh = encrypt_token(refresh_token, settings) if refresh_token else None

    if credential is None:
        credential = GoogleCredential(
            user_id=user_id,
            google_email=google_email,
            google_name=google_name,
            encrypted_access_token=encrypted_access,
            encrypted_refresh_token=encrypted_refresh,
            token_expiry=token_expiry,
            scopes=" ".join(scopes),
        )
        db.add(credential)
    else:
        credential.google_email = google_email or credential.google_email
        if google_name:
            credential.google_name = google_name
        credential.encrypted_access_token = encrypted_access
        # Google may omit refresh_token on re-consent; keep the existing one.
        if encrypted_refresh:
            credential.encrypted_refresh_token = encrypted_refresh
        credential.token_expiry = token_expiry
        credential.scopes = " ".join(scopes)
        credential.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(credential)
    return credential


def get_credential(db: Session, user_id: str) -> GoogleCredential:
    """Return the credential row for a user or raise."""
    credential = db.scalar(select(GoogleCredential).where(GoogleCredential.user_id == user_id))
    if credential is None:
        raise CredentialNotFoundError(f"No Google credentials for user_id={user_id}")
    return credential


def get_decrypted_tokens(
    db: Session,
    user_id: str,
    settings: Settings | None = None,
) -> tuple[GoogleCredential, str, str | None]:
    """Return credential row plus decrypted access and refresh tokens."""
    settings = settings or get_settings()
    credential = get_credential(db, user_id)
    access_token = decrypt_token(credential.encrypted_access_token, settings)
    refresh_token = (
        decrypt_token(credential.encrypted_refresh_token, settings)
        if credential.encrypted_refresh_token
        else None
    )
    return credential, access_token, refresh_token


def delete_credentials(db: Session, user_id: str) -> bool:
    """Delete stored credentials for user_id and any mirror rows with the same email."""
    credential = db.scalar(select(GoogleCredential).where(GoogleCredential.user_id == user_id))
    if credential is None:
        return False
    email = (credential.google_email or "").strip().lower()
    db.delete(credential)
    if email:
        mirrors = db.scalars(
            select(GoogleCredential).where(GoogleCredential.google_email.is_not(None))
        ).all()
        for row in mirrors:
            if (row.google_email or "").strip().lower() == email and row.user_id != user_id:
                db.delete(row)
    db.commit()
    return True


def get_credential_optional(db: Session, user_id: str) -> GoogleCredential | None:
    return db.scalar(select(GoogleCredential).where(GoogleCredential.user_id == user_id))


def find_credential_by_email(db: Session, google_email: str) -> GoogleCredential | None:
    email = google_email.strip().lower()
    if not email:
        return None
    rows = db.scalars(select(GoogleCredential).where(GoogleCredential.google_email.is_not(None))).all()
    for row in rows:
        if (row.google_email or "").strip().lower() == email:
            return row
    return None


def connection_status(db: Session, user_id: str) -> dict:
    """Public status payload — never includes tokens."""
    credential = db.scalar(select(GoogleCredential).where(GoogleCredential.user_id == user_id))
    if credential is None:
        return {"user_id": user_id, "connected": False}
    return {
        "user_id": user_id,
        "connected": True,
        "google_email": credential.google_email,
        "google_name": credential.google_name,
        "scopes": credential.scopes.split(),
        "token_expiry": credential.token_expiry.isoformat() if credential.token_expiry else None,
        "updated_at": credential.updated_at.isoformat() if credential.updated_at else None,
    }
