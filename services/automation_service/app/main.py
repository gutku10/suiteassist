"""Automation Service FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.briefings import router as briefings_router
from app.api.health import router as health_router
from app.config import get_settings
from app.db import init_database
from app.services.scheduler import shutdown_scheduler, start_scheduler


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_database()
    start_scheduler()
    try:
        yield
    finally:
        shutdown_scheduler()


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        description="Background scheduling and daily briefing generation.",
        version="0.5.0",
        lifespan=lifespan,
    )
    application.include_router(health_router)
    application.include_router(briefings_router)
    return application


app = create_app()
