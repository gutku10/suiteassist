from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_briefings_require_user_header():
    response = client.get("/api/v1/briefings")
    assert response.status_code == 401
