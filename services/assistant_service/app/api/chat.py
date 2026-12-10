"""Chat endpoint that runs the LangGraph agent."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.chat import ChatRequest, ChatResponse, MessageResponse
from app.services.chat_service import ChatServiceError, handle_chat

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> ChatResponse:
    try:
        result = handle_chat(
            db,
            user_id=user_id,
            message=payload.message,
            conversation_id=payload.conversation_id,
        )
    except ChatServiceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return ChatResponse(
        conversation_id=result["conversation_id"],
        message=MessageResponse.model_validate(result["message"], from_attributes=True),
        pending_approvals=result["pending_approvals"],
        tool_trace=result["tool_trace"],
        extracted_memories=result.get("extracted_memories", []),
    )
