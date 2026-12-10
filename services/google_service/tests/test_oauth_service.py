"""OAuth service unit tests with an isolated SQLite-compatible fake session."""

import pytest
from cryptography.fernet import Fernet

from app.config import Settings
from app.services import oauth_service


class FakeDB:
    def __init__(self):
        self.added = []
        self.committed = 0
        self.deleted = []
        self._states = {}

    def add(self, obj):
        self.added.append(obj)
        if hasattr(obj, "state"):
            self._states[obj.state] = obj

    def commit(self):
        self.committed += 1

    def delete(self, obj):
        self.deleted.append(obj)
        if hasattr(obj, "state"):
            self._states.pop(obj.state, None)

    def scalar(self, statement):
        # Enough for create_authorization_url which only inserts.
        return None

    def execute(self, statement):
        return None


def test_create_authorization_url_includes_required_params(monkeypatch):
    settings = Settings(
        google_oauth_client_id="client-id",
        google_oauth_client_secret="client-secret",
        google_oauth_redirect_uri="http://localhost:8000/api/v1/google/oauth/callback",
        credentials_encryption_key=Fernet.generate_key().decode(),
    )
    db = FakeDB()

    # Patch select-based helpers unused by create_authorization_url.
    result = oauth_service.create_authorization_url(db, "user-123", settings=settings)

    assert result["user_id"] == "user-123"
    assert "state" in result
    assert "accounts.google.com" in result["authorization_url"]
    assert "client_id=client-id" in result["authorization_url"]
    assert "access_type=offline" in result["authorization_url"]
    assert db.committed == 1
    assert len(db.added) == 1


def test_create_authorization_url_requires_config():
    settings = Settings(google_oauth_client_id="", google_oauth_client_secret="")
    with pytest.raises(oauth_service.OAuthConfigurationError):
        oauth_service.create_authorization_url(FakeDB(), "user-123", settings=settings)


def test_consume_state_rejects_unknown(monkeypatch):
    settings = Settings(
        google_oauth_client_id="client-id",
        google_oauth_client_secret="client-secret",
        credentials_encryption_key=Fernet.generate_key().decode(),
        oauth_state_ttl_seconds=600,
    )

    class DB:
        def scalar(self, _statement):
            return None

        def commit(self):
            return None

        def delete(self, _obj):
            return None

    with pytest.raises(oauth_service.OAuthStateError):
        oauth_service._consume_state(DB(), "missing", settings)
