"""HTTP client for the Memory Service."""

from __future__ import annotations

from typing import Any

import httpx

from app.config import Settings, get_settings


class MemoryServiceError(RuntimeError):
    """Raised when the Memory Service returns an error response."""


class MemoryClient:
    def __init__(self, user_id: str, settings: Settings | None = None):
        self.user_id = user_id
        self.settings = settings or get_settings()

    def _headers(self) -> dict[str, str]:
        return {"X-User-Id": self.user_id}

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.settings.memory_service_url.rstrip('/')}{path}"
        timeout = httpx.Timeout(self.settings.service_http_timeout_seconds)
        with httpx.Client(timeout=timeout) as client:
            response = client.request(method, url, headers=self._headers(), **kwargs)
        if response.status_code >= 400:
            raise MemoryServiceError(
                f"Memory Service {method} {path} failed: {response.status_code} {response.text}"
            )
        if response.status_code == 204 or not response.content:
            return {}
        return response.json()

    def list_memories(
        self,
        query: str | None = None,
        limit: int = 10,
        semantic: bool = True,
    ) -> dict:
        params: dict[str, Any] = {"limit": limit, "semantic": str(semantic).lower()}
        if query:
            params["query"] = query
        return self._request("GET", "/api/v1/memories", params=params)

    def create_memory(self, payload: dict) -> dict:
        return self._request("POST", "/api/v1/memories", json=payload)

    def extract_memories(self, text: str, source: str = "conversation", source_ref: str | None = None) -> dict:
        payload: dict[str, Any] = {"text": text, "source": source}
        if source_ref:
            payload["source_ref"] = source_ref
        return self._request("POST", "/api/v1/memories/extract", json=payload)
