"""Environment-based configuration for the Google Service."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Service settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Google Service"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: str = (
        "postgresql+psycopg://executive:executive_dev_password@postgres:5432/executive_assistant"
    )

    # OAuth client (from Google Cloud Console)
    google_oauth_client_id: str = ""
    google_oauth_client_secret: str = ""
    google_oauth_redirect_uri: str = "http://localhost:8000/api/v1/google/oauth/callback"

    # Where to send the browser after a successful OAuth callback
    oauth_success_redirect_url: str = "http://localhost:5173/google/connected"
    oauth_failure_redirect_url: str = "http://localhost:5173/google/error"

    # Fernet key for encrypting tokens at rest (url-safe base64-encoded 32-byte key)
    credentials_encryption_key: str = ""

    # Space-separated OAuth scopes
    google_oauth_scopes: str = (
        "openid "
        "https://www.googleapis.com/auth/userinfo.email "
        "https://www.googleapis.com/auth/userinfo.profile "
        "https://www.googleapis.com/auth/gmail.modify "
        "https://www.googleapis.com/auth/gmail.compose "
        "https://www.googleapis.com/auth/calendar"
    )

    google_api_timeout_seconds: float = 30.0
    oauth_state_ttl_seconds: int = 600

    @property
    def oauth_scope_list(self) -> list[str]:
        return [scope for scope in self.google_oauth_scopes.split() if scope]


@lru_cache
def get_settings() -> Settings:
    return Settings()
