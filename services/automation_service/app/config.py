"""Environment-based configuration for the Automation Service."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Service settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Automation Service"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: str = (
        "postgresql+psycopg://executive:executive_dev_password@postgres:5432/executive_assistant"
    )

    google_service_url: str = "http://google_service:8002"
    memory_service_url: str = "http://memory_service:8003"
    service_http_timeout_seconds: float = 30.0

    openai_api_key: str = ""
    openai_base_url: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_timeout_seconds: float = 60.0

    # Comma-separated user IDs that receive briefings when no DB settings exist yet.
    default_briefing_user_ids: str = "demo-user"
    default_timezone: str = "Asia/Kolkata"
    briefing_hour: int = 9
    briefing_minute: int = 0
    scheduler_enabled: bool = True

    @property
    def default_user_id_list(self) -> list[str]:
        return [item.strip() for item in self.default_briefing_user_ids.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
