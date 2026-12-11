PROTECTED = [
    ("GET", "/api/v1/google/status"),
    ("GET", "/api/v1/conversations"),
    ("GET", "/api/v1/approvals"),
    ("GET", "/api/v1/memories"),
    ("GET", "/api/v1/briefings"),
]


def test_protected_routes_require_user_header(client):
    for method, path in PROTECTED:
        response = client.request(method, path)
        assert response.status_code == 401, path


def test_google_status_does_not_expose_tokens(client):
    response = client.get("/api/v1/google/status", headers={"X-User-Id": "demo-user"})
    assert response.status_code == 200
    payload = response.json()
    blob = str(payload).lower()
    assert "access_token" not in blob
    assert "refresh_token" not in blob
    assert "client_secret" not in blob
    assert "connected" in payload
