from datetime import datetime

from pydantic import BaseModel, Field


class CreateMemoryRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    memory_type: str = "fact"
    source: str | None = None


class MemoryResponse(BaseModel):
    id: int
    user_id: str
    memory_type: str
    content: str
    source: str | None
    created_at: datetime
    updated_at: datetime
