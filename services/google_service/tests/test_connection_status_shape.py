"""Ensure Google status payloads never include OAuth tokens."""

from app.services.credential_store import connection_status


class _ScalarResult:
    def __init__(self, value):
        self._value = value


class FakeDB:
    def __init__(self, credential=None):
        self.credential = credential

    def scalar(self, _statement):
        return self.credential


def test_connection_status_disconnected_has_no_secrets():
    payload = connection_status(FakeDB(None), "demo-user")
    assert payload == {"user_id": "demo-user", "connected": False}
    for key in ("access_token", "refresh_token", "token", "credentials"):
        assert key not in payload


def test_connection_status_connected_has_no_secrets():
    class Cred:
        google_email = "user@example.com"
        google_name = "Demo User"
        scopes = "https://www.googleapis.com/auth/gmail.readonly"
        token_expiry = None
        updated_at = None

    payload = connection_status(FakeDB(Cred()), "demo-user")
    assert payload["connected"] is True
    assert payload["google_email"] == "user@example.com"
    assert payload["google_name"] == "Demo User"
    blob = str(payload).lower()
    assert "access_token" not in blob
    assert "refresh_token" not in blob
