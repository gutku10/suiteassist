"""Health endpoints for the API Gateway."""

import logging

import httpx
from fastapi import APIRouter

from app.config import get_settings

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    """Return gateway process health without probing dependencies."""
    settings = get_settings()
    return {"service": settings.app_name, "status": "healthy"}


@router.get("/api/v1/health/services")
async def services_health() -> dict:
    """
    Aggregate health of internal services.

    The gateway itself is always included. Downstream checks use short timeouts
    and report unreachable services as unhealthy instead of failing the request.
    """
    settings = get_settings()
    targets = {
        "assistant_service": settings.assistant_service_url,
        "google_service": settings.google_service_url,
        "memory_service": settings.memory_service_url,
        "automation_service": settings.automation_service_url,
    }

    services: dict[str, dict] = {
        "api_gateway": {"service": settings.app_name, "status": "healthy"},
    }

    timeout = httpx.Timeout(settings.internal_health_timeout_seconds)
    async with httpx.AsyncClient(timeout=timeout) as client:
        for name, base_url in targets.items():
            url = f"{base_url.rstrip('/')}/health"
            try:
                response = await client.get(url)
                if response.status_code == 200:
                    payload = response.json()
                    services[name] = {
                        "service": payload.get("service", name),
                        "status": payload.get("status", "healthy"),
                    }
                else:
                    services[name] = {
                        "service": name,
                        "status": "unhealthy",
                        "detail": f"HTTP {response.status_code}",
                    }
            except httpx.HTTPError as exc:
                logger.warning("Health check failed for %s: %s", name, exc.__class__.__name__)
                services[name] = {
                    "service": name,
                    "status": "unhealthy",
                    "detail": "unreachable",
                }

    overall = (
        "healthy"
        if all(item.get("status") == "healthy" for item in services.values())
        else "degraded"
    )
    return {"status": overall, "services": services}
