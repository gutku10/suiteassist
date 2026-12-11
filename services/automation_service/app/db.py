"""SQLAlchemy engine and session helpers for the Automation Service schema."""

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for Automation Service tables."""


engine = create_engine(get_settings().database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_database() -> None:
    with engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS automation"))
        # Prototype-friendly column adds for existing local volumes.
        connection.execute(
            text(
                """
                ALTER TABLE IF EXISTS automation.briefing_settings
                ADD COLUMN IF NOT EXISTS send_hour INTEGER NOT NULL DEFAULT 9
                """
            )
        )
        connection.execute(
            text(
                """
                ALTER TABLE IF EXISTS automation.briefing_settings
                ADD COLUMN IF NOT EXISTS send_minute INTEGER NOT NULL DEFAULT 0
                """
            )
        )
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
