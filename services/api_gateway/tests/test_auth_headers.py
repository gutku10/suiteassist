"""Protected gateway routes require provisional X-User-Id."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

PROTECTED = [
    ("GET", "/api/v1/google/status"),
    ("GET", "/api/v1/conversations"),
    ("GET", "/api/v1/approvals"),
    ("GET", "/api/v1/memories"),
    ("GET", "/api/v1/briefings"),
    ("GET", "/api/v1/briefing-settings"),
]


def test_protected_routes_require_user_header():
    for method, path in PROTECTED:
        response = client.request(method, path)
        assert response.status_code == 401, path
        assert "X-User-Id" in response.json()["detail"]
