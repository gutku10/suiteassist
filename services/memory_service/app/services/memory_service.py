"""Basic memory create/list (keyword filter). Semantic search is Phase 4."""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.memory import Memory


def create_memory(
    db: Session,
    *,
    user_id: str,
    content: str,
    memory_type: str = "fact",
    source: str | None = None,
) -> Memory:
    row = Memory(
        user_id=user_id,
        content=content,
        memory_type=memory_type,
        source=source,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_memories(
    db: Session,
    *,
    user_id: str,
    query: str | None = None,
    limit: int = 10,
) -> list[Memory]:
    statement = select(Memory).where(Memory.user_id == user_id)
    if query:
        like = f"%{query}%"
        statement = statement.where(
            or_(Memory.content.ilike(like), Memory.memory_type.ilike(like))
        )
    statement = statement.order_by(Memory.updated_at.desc()).limit(limit)
    return list(db.scalars(statement))


def delete_memory(db: Session, *, user_id: str, memory_id: int) -> bool:
    row = db.scalar(select(Memory).where(Memory.id == memory_id, Memory.user_id == user_id))
    if row is None:
        return False
    db.delete(row)
    db.commit()
    return True
