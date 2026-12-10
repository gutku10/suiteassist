"""Memory CRUD HTTP endpoints (keyword search until Phase 4)."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.memory import CreateMemoryRequest, MemoryResponse
from app.services import memory_service

router = APIRouter(prefix="/api/v1/memories", tags=["memories"])


@router.post("", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
def create_memory(
    payload: CreateMemoryRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> MemoryResponse:
    row = memory_service.create_memory(
        db,
        user_id=user_id,
        content=payload.content,
        memory_type=payload.memory_type,
        source=payload.source,
    )
    return MemoryResponse.model_validate(row, from_attributes=True)


@router.get("", response_model=dict)
def list_memories(
    query: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    rows = memory_service.list_memories(db, user_id=user_id, query=query, limit=limit)
    return {
        "items": [MemoryResponse.model_validate(row, from_attributes=True).model_dump() for row in rows]
    }


@router.delete("/{memory_id}")
def delete_memory(
    memory_id: int,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    deleted = memory_service.delete_memory(db, user_id=user_id, memory_id=memory_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")
    return {"status": "deleted", "id": memory_id}
