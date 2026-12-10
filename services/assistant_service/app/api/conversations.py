"""Conversation and message HTTP endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.chat import ConversationResponse, CreateConversationRequest, MessageResponse
from app.services import conversation_service

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


@router.post("", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: CreateConversationRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> ConversationResponse:
    conversation = conversation_service.create_conversation(db, user_id, payload.title)
    return ConversationResponse.model_validate(conversation, from_attributes=True)


@router.get("", response_model=list[ConversationResponse])
def list_conversations(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> list[ConversationResponse]:
    rows = conversation_service.list_conversations(db, user_id)
    return [ConversationResponse.model_validate(row, from_attributes=True) for row in rows]


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
def list_messages(
    conversation_id: int,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> list[MessageResponse]:
    conversation = conversation_service.get_conversation(db, conversation_id, user_id)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    rows = conversation_service.list_messages(db, conversation_id, user_id)
    return [MessageResponse.model_validate(row, from_attributes=True) for row in rows]
