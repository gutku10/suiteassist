"""Shared FastAPI dependencies for the Google Service."""

from fastapi import Header, HTTPException, status


def require_user_id(x_user_id: str | None = Header(default=None, alias="X-User-Id")) -> str:
    """
    Provisional user identity until the API Gateway owns real sessions.

    Downstream services and clients must pass X-User-Id explicitly in Phase 2.
    """
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    return x_user_id.strip()
