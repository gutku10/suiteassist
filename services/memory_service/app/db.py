"""SQLAlchemy engine and session helpers for the Memory Service schema."""

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for Memory Service tables."""


engine = create_engine(get_settings().database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_database() -> None:
    """Ensure schema, pgvector, tables, and Phase 4 columns exist."""
    settings = get_settings()
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS memory"))

    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    # Upgrade older Phase 3 tables in place without a full migration tool.
    alter_statements = [
        "ALTER TABLE memory.memories ADD COLUMN IF NOT EXISTS source_ref VARCHAR(255)",
        f"ALTER TABLE memory.memories ADD COLUMN IF NOT EXISTS embedding vector({settings.embedding_dimensions})",
        "ALTER TABLE memory.memories ADD COLUMN IF NOT EXISTS metadata JSONB",
        "ALTER TABLE memory.memories ADD COLUMN IF NOT EXISTS confidence DOUBLE PRECISION",
    ]
    with engine.begin() as connection:
        for statement in alter_statements:
            connection.execute(text(statement))
        # HNSW works on small/empty tables; skip quietly if unsupported.
        try:
            connection.execute(
                text(
                    """
                    CREATE INDEX IF NOT EXISTS ix_memory_memories_embedding_hnsw
                    ON memory.memories
                    USING hnsw (embedding vector_cosine_ops)
                    """
                )
            )
        except Exception:  # noqa: BLE001
            pass
