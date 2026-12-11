"""Memory CRUD with semantic retrieval, duplicate detection, and light conflict handling."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.models.memory import Memory
from app.services.embeddings import EmbeddingError, embed_text


def create_memory(
    db: Session,
    *,
    user_id: str,
    content: str,
    memory_type: str = "fact",
    source: str | None = None,
    source_ref: str | None = None,
    confidence: float | None = None,
    metadata: dict[str, Any] | None = None,
    settings: Settings | None = None,
) -> tuple[Memory, str]:
    """
    Create or upsert a memory.

    Returns (memory, action) where action is created|updated|duplicate_skipped.
    """
    settings = settings or get_settings()
    embedding: list[float] | None = None
    try:
        embedding = embed_text(content, settings)
    except EmbeddingError:
        # Persist without embedding when provider is unavailable; keyword search still works.
        embedding = None

    if embedding is not None:
        nearest = _nearest_memory(db, user_id=user_id, embedding=embedding)
        if nearest is not None:
            memory, distance = nearest
            if distance <= settings.duplicate_distance_threshold:
                if memory.content.strip() == content.strip() and memory.memory_type == memory_type:
                    return memory, "duplicate_skipped"
                # Near-duplicate / conflict: keep one record and refresh content/metadata.
                previous_content = memory.content
                memory.content = content
                memory.memory_type = memory_type
                memory.source = source or memory.source
                memory.source_ref = source_ref or memory.source_ref
                memory.embedding = embedding
                memory.confidence = confidence
                meta = dict(memory.metadata_json or {})
                meta["last_conflict_resolution"] = {
                    "previous_content": previous_content,
                    "resolved_at": datetime.now(timezone.utc).isoformat(),
                    "distance": distance,
                }
                if metadata:
                    meta.update(metadata)
                memory.metadata_json = meta
                memory.updated_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(memory)
                return memory, "updated"
            if distance <= settings.conflict_distance_threshold:
                metadata = {
                    **(metadata or {}),
                    "related_memory_id": memory.id,
                    "related_distance": distance,
                }

    row = Memory(
        user_id=user_id,
        content=content,
        memory_type=memory_type,
        source=source,
        source_ref=source_ref,
        embedding=embedding,
        confidence=confidence,
        metadata_json=metadata,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row, "created"


def list_memories(
    db: Session,
    *,
    user_id: str,
    query: str | None = None,
    limit: int = 10,
    semantic: bool = True,
    settings: Settings | None = None,
) -> list[dict[str, Any]]:
    """List memories. Uses semantic search when query is provided and embeddings work."""
    settings = settings or get_settings()
    if query and semantic:
        try:
            semantic_hits = search_memories_semantic(
                db,
                user_id=user_id,
                query=query,
                limit=limit,
                settings=settings,
            )
            if semantic_hits:
                return semantic_hits
            # Fall through to keyword search when embeddings are missing/empty.
        except EmbeddingError:
            pass

    statement = select(Memory).where(Memory.user_id == user_id)
    if query:
        like = f"%{query}%"
        statement = statement.where(
            or_(Memory.content.ilike(like), Memory.memory_type.ilike(like))
        )
    statement = statement.order_by(Memory.updated_at.desc()).limit(limit)
    rows = list(db.scalars(statement))
    return [_serialize(row) for row in rows]


def search_memories_semantic(
    db: Session,
    *,
    user_id: str,
    query: str,
    limit: int = 10,
    settings: Settings | None = None,
) -> list[dict[str, Any]]:
    settings = settings or get_settings()
    query_embedding = embed_text(query, settings)
    # Cosine distance via pgvector; filter to the current user only.
    sql = text(
        """
        SELECT id, user_id, memory_type, content, source, source_ref, metadata, confidence,
               created_at, updated_at,
               (embedding <=> CAST(:embedding AS vector)) AS distance
        FROM memory.memories
        WHERE user_id = :user_id
          AND embedding IS NOT NULL
        ORDER BY embedding <=> CAST(:embedding AS vector)
        LIMIT :limit
        """
    )
    result = db.execute(
        sql,
        {
            "user_id": user_id,
            "embedding": _vector_literal(query_embedding),
            "limit": limit,
        },
    )
    items: list[dict[str, Any]] = []
    for row in result.mappings():
        item = dict(row)
        distance = float(item.pop("distance"))
        item["distance"] = distance
        item["score"] = max(0.0, 1.0 - distance)
        items.append(item)
    return items


def get_memory(db: Session, *, user_id: str, memory_id: int) -> Memory | None:
    return db.scalar(select(Memory).where(Memory.id == memory_id, Memory.user_id == user_id))


def update_memory(
    db: Session,
    *,
    user_id: str,
    memory_id: int,
    content: str | None = None,
    memory_type: str | None = None,
    source: str | None = None,
    settings: Settings | None = None,
) -> Memory | None:
    settings = settings or get_settings()
    row = get_memory(db, user_id=user_id, memory_id=memory_id)
    if row is None:
        return None
    if content is not None:
        row.content = content
        try:
            row.embedding = embed_text(content, settings)
        except EmbeddingError:
            pass
    if memory_type is not None:
        row.memory_type = memory_type
    if source is not None:
        row.source = source
    row.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)
    return row


def delete_memory(db: Session, *, user_id: str, memory_id: int) -> bool:
    row = get_memory(db, user_id=user_id, memory_id=memory_id)
    if row is None:
        return False
    db.delete(row)
    db.commit()
    return True


def _nearest_memory(
    db: Session,
    *,
    user_id: str,
    embedding: list[float],
) -> tuple[Memory, float] | None:
    sql = text(
        """
        SELECT id, (embedding <=> CAST(:embedding AS vector)) AS distance
        FROM memory.memories
        WHERE user_id = :user_id
          AND embedding IS NOT NULL
        ORDER BY embedding <=> CAST(:embedding AS vector)
        LIMIT 1
        """
    )
    row = db.execute(
        sql,
        {"user_id": user_id, "embedding": _vector_literal(embedding)},
    ).first()
    if row is None:
        return None
    memory = db.get(Memory, row.id)
    if memory is None:
        return None
    return memory, float(row.distance)


def _vector_literal(values: list[float]) -> str:
    return "[" + ",".join(str(float(v)) for v in values) + "]"


def _serialize(row: Memory) -> dict[str, Any]:
    return {
        "id": row.id,
        "user_id": row.user_id,
        "memory_type": row.memory_type,
        "content": row.content,
        "source": row.source,
        "source_ref": row.source_ref,
        "metadata": row.metadata_json,
        "confidence": row.confidence,
        "created_at": row.created_at,
        "updated_at": row.updated_at,
    }
