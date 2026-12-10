from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CreateMemoryRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    memory_type: str = "fact"
    source: str | None = None
    source_ref: str | None = None
    confidence: float | None = None
    metadata: dict[str, Any] | None = None


class UpdateMemoryRequest(BaseModel):
    content: str | None = Field(default=None, min_length=1, max_length=4000)
    memory_type: str | None = None
    source: str | None = None


class MemoryResponse(BaseModel):
    id: int
    user_id: str
    memory_type: str
    content: str
    source: str | None = None
    source_ref: str | None = None
    metadata: dict[str, Any] | None = None
    confidence: float | None = None
    distance: float | None = None
    score: float | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    action: str | None = None


class ExtractMemoriesRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    source: str = "conversation"
    source_ref: str | None = None
