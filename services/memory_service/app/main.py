"""Memory Service FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.memories import router as memories_router
from app.config import get_settings
from app.db import init_database


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_database()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        description="Persistent user memory, embeddings, and semantic retrieval via pgvector.",
        version="0.3.0",
        lifespan=lifespan,
    )
    application.include_router(health_router)
    application.include_router(memories_router)
    return application


app = create_app()
