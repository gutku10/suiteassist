"""Health endpoint."""

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Return process health without probing the database."""
    settings = get_settings()
    return {"service": settings.app_name, "status": "healthy"}
