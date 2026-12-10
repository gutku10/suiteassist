"""Memory CRUD + semantic search + extraction endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.memory import (
    CreateMemoryRequest,
    ExtractMemoriesRequest,
    MemoryResponse,
    UpdateMemoryRequest,
)
from app.services import memory_service
from app.services.extraction import extract_candidate_memories

router = APIRouter(prefix="/api/v1/memories", tags=["memories"])


def _to_response(item: dict | object, action: str | None = None) -> MemoryResponse:
    if hasattr(item, "id"):
        payload = {
            "id": item.id,
            "user_id": item.user_id,
            "memory_type": item.memory_type,
            "content": item.content,
            "source": item.source,
            "source_ref": getattr(item, "source_ref", None),
            "metadata": getattr(item, "metadata_json", None),
            "confidence": getattr(item, "confidence", None),
            "created_at": item.created_at,
            "updated_at": item.updated_at,
            "action": action,
        }
    else:
        payload = dict(item)
        if "metadata_json" in payload and "metadata" not in payload:
            payload["metadata"] = payload.pop("metadata_json")
        payload["action"] = action
    return MemoryResponse.model_validate(payload)


@router.post("", response_model=MemoryResponse, status_code=status.HTTP_201_CREATED)
def create_memory(
    payload: CreateMemoryRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> MemoryResponse:
    row, action = memory_service.create_memory(
        db,
        user_id=user_id,
        content=payload.content,
        memory_type=payload.memory_type,
        source=payload.source,
        source_ref=payload.source_ref,
        confidence=payload.confidence,
        metadata=payload.metadata,
    )
    status_code = status.HTTP_200_OK if action != "created" else status.HTTP_201_CREATED
    response = _to_response(row, action=action)
    # FastAPI uses decorator status by default; keep body action explicit.
    _ = status_code
    return response


@router.get("", response_model=dict)
def list_memories(
    query: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    semantic: bool = Query(default=True),
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    rows = memory_service.list_memories(
        db,
        user_id=user_id,
        query=query,
        limit=limit,
        semantic=semantic,
    )
    return {"items": [_to_response(row).model_dump(mode="json") for row in rows]}


@router.post("/extract", response_model=dict)
def extract_memories(
    payload: ExtractMemoriesRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> dict:
    """
    Extract durable memories from conversation/email/calendar text and upsert them.

    Source text is treated as untrusted.
    """
    candidates = extract_candidate_memories(payload.text)
    saved = []
    for candidate in candidates:
        row, action = memory_service.create_memory(
            db,
            user_id=user_id,
            content=candidate["content"],
            memory_type=candidate["memory_type"],
            source=payload.source,
            source_ref=payload.source_ref,
            confidence=candidate.get("confidence"),
            metadata={"extractor": "phase4"},
        )
        saved.append(_to_response(row, action=action).model_dump(mode="json"))
    return {"extracted": len(candidates), "items": saved}


@router.get("/{memory_id}", response_model=MemoryResponse)
def get_memory(
    memory_id: int,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> MemoryResponse:
    row = memory_service.get_memory(db, user_id=user_id, memory_id=memory_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")
    return _to_response(row)


@router.patch("/{memory_id}", response_model=MemoryResponse)
def update_memory(
    memory_id: int,
    payload: UpdateMemoryRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> MemoryResponse:
    row = memory_service.update_memory(
        db,
        user_id=user_id,
        memory_id=memory_id,
        content=payload.content,
        memory_type=payload.memory_type,
        source=payload.source,
    )
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Memory not found")
    return _to_response(row, action="updated")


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
