"""Environment-based configuration for the Memory Service."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Service settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Memory Service"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: str = (
        "postgresql+psycopg://executive:executive_dev_password@postgres:5432/executive_assistant"
    )

    openai_api_key: str = ""
    openai_base_url: str = ""
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536

    # Cosine distance thresholds (pgvector <=>). Lower = more similar.
    duplicate_distance_threshold: float = 0.12
    conflict_distance_threshold: float = 0.22

    openai_timeout_seconds: float = 60.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
