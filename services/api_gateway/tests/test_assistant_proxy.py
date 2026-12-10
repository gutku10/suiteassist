"""Gateway assistant proxy auth tests."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_chat_requires_user_header():
    response = client.post("/api/v1/chat", json={"message": "hello"})
    assert response.status_code == 401
