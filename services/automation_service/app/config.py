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


@lru_cache
def get_settings() -> Settings:
    return Settings()
