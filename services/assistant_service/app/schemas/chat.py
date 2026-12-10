"""Request/response schemas for assistant chat APIs."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class CreateConversationRequest(BaseModel):
    title: str | None = None


class ConversationResponse(BaseModel):
    id: int
    user_id: str
    title: str | None
    created_at: datetime
    updated_at: datetime


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: int | None = None


class ChatResponse(BaseModel):
    conversation_id: int
    message: MessageResponse
    pending_approvals: list[dict[str, Any]] = Field(default_factory=list)
    tool_trace: list[str] = Field(default_factory=list)
    extracted_memories: list[dict[str, Any]] = Field(default_factory=list)


class ApprovalResponse(BaseModel):
    id: int
    user_id: str
    conversation_id: int | None
    action_type: str
    payload: dict[str, Any]
    status: str
    result: dict[str, Any] | None = None
    created_at: datetime
    resolved_at: datetime | None = None
