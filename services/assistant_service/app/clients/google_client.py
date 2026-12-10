"""HTTP client for the Google Service."""

from __future__ import annotations

from typing import Any

import httpx

from app.config import Settings, get_settings


class GoogleServiceError(RuntimeError):
    """Raised when the Google Service returns an error response."""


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
        if response.status_code == 204 or not response.content:
            return {}
        return response.json()

    def status(self) -> dict:
        return self._request("GET", "/api/v1/oauth/status")

    def search_emails(self, query: str | None = None, max_results: int = 10) -> dict:
        params: dict[str, Any] = {"max_results": max_results}
        if query:
            params["query"] = query
        return self._request("GET", "/api/v1/gmail/messages", params=params)

    def get_email(self, message_id: str) -> dict:
        return self._request("GET", f"/api/v1/gmail/messages/{message_id}")

    def send_email(self, payload: dict) -> dict:
        return self._request("POST", "/api/v1/gmail/messages/send", json=payload)

    def trash_email(self, message_id: str) -> dict:
        return self._request("POST", f"/api/v1/gmail/messages/{message_id}/trash")

    def modify_email_labels(self, message_id: str, payload: dict) -> dict:
        return self._request("POST", f"/api/v1/gmail/messages/{message_id}/labels", json=payload)

    def list_events(
        self,
        *,
        time_min: str | None = None,
        time_max: str | None = None,
        max_results: int = 20,
        query: str | None = None,
    ) -> dict:
        params: dict[str, Any] = {"max_results": max_results}
        if time_min:
            params["time_min"] = time_min
        if time_max:
            params["time_max"] = time_max
        if query:
            params["query"] = query
        return self._request("GET", "/api/v1/calendar/events", params=params)

    def get_event(self, event_id: str) -> dict:
        return self._request("GET", f"/api/v1/calendar/events/{event_id}")

    def create_event(self, payload: dict) -> dict:
        return self._request("POST", "/api/v1/calendar/events", json=payload)

    def update_event(self, event_id: str, payload: dict) -> dict:
        return self._request("PATCH", f"/api/v1/calendar/events/{event_id}", json=payload)

    def delete_event(self, event_id: str) -> dict:
        return self._request("DELETE", f"/api/v1/calendar/events/{event_id}")

    def freebusy(self, payload: dict) -> dict:
        return self._request("POST", "/api/v1/calendar/freebusy", json=payload)
