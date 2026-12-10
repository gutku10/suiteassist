"""Environment-based configuration for the Assistant Service."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Service settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Assistant Service"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: str = (
        "postgresql+psycopg://executive:executive_dev_password@postgres:5432/executive_assistant"
    )

    # Works with OpenAI, Ollama, Groq, and other OpenAI-compatible providers.
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = ""
    openai_timeout_seconds: float = 60.0

    google_service_url: str = "http://google_service:8002"
    memory_service_url: str = "http://memory_service:8003"
    service_http_timeout_seconds: float = 30.0

    # Hard cap on model↔tool loops for a single user message.
    max_agent_iterations: int = 8


@lru_cache
def get_settings() -> Settings:
    return Settings()
