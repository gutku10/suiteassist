"""Health endpoint tests for the Automation Service."""

from unittest.mock import patch

from fastapi.testclient import TestClient


@patch("app.main.start_scheduler", return_value=None)
@patch("app.main.init_database")
def test_health_returns_service_name_and_status(_mock_init_database, _mock_scheduler):
    from app.main import create_app

    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "Automation Service"
    assert payload["status"] == "healthy"
