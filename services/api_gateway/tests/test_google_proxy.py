"""Gateway Google proxy route tests."""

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


def test_google_status_requires_user_header():
    response = client.get("/api/v1/google/status")
    assert response.status_code == 401


def test_google_status_proxies_to_google_service(monkeypatch):
    class FakeResponse:
        def __init__(self):
            self.status_code = 200
            self.content = b'{"connected":false,"user_id":"user-1"}'
            self.headers = {"content-type": "application/json"}

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def request(self, method, url, content=None, headers=None):
            assert method == "GET"
            assert url.endswith("/api/v1/oauth/status")
            assert headers["X-User-Id"] == "user-1"
            return FakeResponse()

    monkeypatch.setattr("app.api.google.httpx.AsyncClient", FakeAsyncClient)
    response = client.get("/api/v1/google/status", headers={"X-User-Id": "user-1"})
    assert response.status_code == 200
    assert response.json()["connected"] is False
