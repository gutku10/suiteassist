"""HTTP client for Memory Service used by automation jobs."""

from __future__ import annotations

from typing import Any

import httpx

from app.config import Settings, get_settings


class MemoryServiceError(RuntimeError):
    pass


class MemoryClient:
    def __init__(self, user_id: str, settings: Settings | None = None):
        self.user_id = user_id
        self.settings = settings or get_settings()

    def _headers(self) -> dict[str, str]:
        return {"X-User-Id": self.user_id}

    def list_memories(self, query: str | None = None, limit: int = 20) -> dict:
        params: dict[str, Any] = {"limit": limit, "semantic": "true"}
        if query:
            params["query"] = query
        url = f"{self.settings.memory_service_url.rstrip('/')}/api/v1/memories"
        timeout = httpx.Timeout(self.settings.service_http_timeout_seconds)
        with httpx.Client(timeout=timeout) as client:
            response = client.get(url, headers=self._headers(), params=params)
        if response.status_code >= 400:
            raise MemoryServiceError(
                f"Memory Service list failed: {response.status_code} {response.text}"
            )
        return response.json()
