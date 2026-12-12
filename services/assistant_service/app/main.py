"""Assistant Service FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.approvals import router as approvals_router
from app.api.chat import router as chat_router
from app.api.conversations import router as conversations_router
from app.api.health import router as health_router
from app.api.workspaces import router as workspaces_router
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
        description="LLM integration, LangGraph agent orchestration, conversations, and tool calling.",
        version="0.3.0",
        lifespan=lifespan,
    )
    application.include_router(health_router)
    application.include_router(conversations_router)
    application.include_router(chat_router)
    application.include_router(approvals_router)
    application.include_router(workspaces_router)
    return application


app = create_app()
