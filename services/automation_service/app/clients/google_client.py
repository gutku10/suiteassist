"""HTTP client for Google Service used by automation jobs."""

from __future__ import annotations

from typing import Any

import httpx

from app.config import Settings, get_settings


class GoogleServiceError(RuntimeError):
    pass


class GoogleClient:
    def __init__(self, user_id: str, settings: Settings | None = None):
        self.user_id = user_id
        self.settings = settings or get_settings()

    def _headers(self) -> dict[str, str]:
        return {"X-User-Id": self.user_id}

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.settings.google_service_url.rstrip('/')}{path}"
        timeout = httpx.Timeout(self.settings.service_http_timeout_seconds)
        with httpx.Client(timeout=timeout) as client:
            response = client.request(method, url, headers=self._headers(), **kwargs)
        if response.status_code >= 400:
            raise GoogleServiceError(
                f"Google Service {method} {path} failed: {response.status_code} {response.text}"
            )
        if not response.content:
            return {}
        return response.json()

    def status(self) -> dict:
        return self._request("GET", "/api/v1/oauth/status")

    def list_events(self, *, time_min: str, time_max: str, max_results: int = 50) -> dict:
        return self._request(
            "GET",
            "/api/v1/calendar/events",
            params={"time_min": time_min, "time_max": time_max, "max_results": max_results},
        )

    def search_emails(self, query: str, max_results: int = 15) -> dict:
        return self._request(
            "GET",
            "/api/v1/gmail/messages",
            params={"query": query, "max_results": max_results},
        )

    def get_email(self, message_id: str) -> dict:
        return self._request("GET", f"/api/v1/gmail/messages/{message_id}")

    def send_email(
        self,
        *,
        to: list[str],
        subject: str,
        body: str,
        html_body: str | None = None,
    ) -> dict:
        payload: dict = {"to": to, "subject": subject, "body": body}
        if html_body:
            payload["html_body"] = html_body
        return self._request(
            "POST",
            "/api/v1/gmail/messages/send",
            json=payload,
        )
