"""Health endpoint tests for the API Gateway."""

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app


@pytest.fixture(autouse=True)
def clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


client = TestClient(app)


def test_health_returns_service_name_and_status():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "API Gateway"
    assert payload["status"] == "healthy"


def test_services_health_aggregates_downstream(monkeypatch):
    class FakeResponse:
        def __init__(self, payload: dict, status_code: int = 200):
            self._payload = payload
            self.status_code = status_code

        def json(self) -> dict:
            return self._payload

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def get(self, url: str):
            mapping = {
                "http://assistant_service:8001/health": {
                    "service": "Assistant Service",
                    "status": "healthy",
                },
                "http://google_service:8002/health": {
                    "service": "Google Service",
                    "status": "healthy",
                },
                "http://memory_service:8003/health": {
                    "service": "Memory Service",
                    "status": "healthy",
                },
                "http://automation_service:8004/health": {
                    "service": "Automation Service",
                    "status": "healthy",
                },
            }
            if url not in mapping:
                raise httpx.ConnectError("unreachable")
            return FakeResponse(mapping[url])

    monkeypatch.setattr("app.api.health.httpx.AsyncClient", FakeAsyncClient)

    response = client.get("/api/v1/health/services")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    assert payload["services"]["api_gateway"]["status"] == "healthy"
    assert payload["services"]["assistant_service"]["status"] == "healthy"
    assert payload["services"]["google_service"]["status"] == "healthy"
    assert payload["services"]["memory_service"]["status"] == "healthy"
    assert payload["services"]["automation_service"]["status"] == "healthy"
