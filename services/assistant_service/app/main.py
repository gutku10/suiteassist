"""Assistant Service FastAPI application."""

import logging

from fastapi import FastAPI

from app.api.health import router as health_router
from app.config import get_settings


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        description="LLM integration, LangGraph agent orchestration, conversations, and tool calling.",
        version="0.1.0",
    )
    application.include_router(health_router)
    return application


app = create_app()
