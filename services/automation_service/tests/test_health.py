"""Health endpoint tests for the Automation Service."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_service_name_and_status():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "Automation Service"
    assert payload["status"] == "healthy"
