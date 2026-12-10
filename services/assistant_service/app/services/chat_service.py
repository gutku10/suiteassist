"""Orchestrate a chat turn: persist messages, run agent, return approvals."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.agent.graph import run_agent
from app.config import get_settings
from app.models.conversation import AgentRun
from app.services import approval_service, conversation_service


class ChatServiceError(RuntimeError):
    """Raised for chat orchestration failures."""


def handle_chat(
    db: Session,
    *,
    user_id: str,
    message: str,
    conversation_id: int | None = None,
) -> dict:
    settings = get_settings()
    if not settings.openai_api_key:
        raise ChatServiceError("OPENAI_API_KEY is not configured")

    if conversation_id is None:
        conversation = conversation_service.create_conversation(db, user_id)
    else:
        conversation = conversation_service.get_conversation(db, conversation_id, user_id)
        if conversation is None:
            raise ChatServiceError("Conversation not found")

    history_rows = conversation_service.list_messages(db, conversation.id, user_id)
    history = [{"role": row.role, "content": row.content} for row in history_rows]
    conversation_service.add_message(db, conversation.id, "user", message)

    try:
        agent_result = run_agent(
            user_id=user_id,
            conversation_id=conversation.id,
            db=db,
            history=history,
            user_message=message,
            settings=settings,
        )
        status = "completed"
        error = None
    except Exception as exc:  # noqa: BLE001 - persist failure for debugging
        agent_result = {
            "content": f"Sorry, I hit an error while processing that request: {exc}",
            "tool_trace": [],
            "iterations": 0,
        }
        status = "failed"
        error = str(exc)

    assistant_message = conversation_service.add_message(
        db,
        conversation.id,
        "assistant",
        agent_result["content"],
    )

    run = AgentRun(
        user_id=user_id,
        conversation_id=conversation.id,
        status=status,
        iterations=agent_result.get("iterations", 0),
        error=error,
        tool_trace=agent_result.get("tool_trace", []),
    )
    db.add(run)
    db.commit()

    pending = approval_service.list_pending(db, user_id)
    return {
        "conversation_id": conversation.id,
        "message": assistant_message,
        "pending_approvals": [
            {
                "id": item.id,
                "action_type": item.action_type,
                "payload": item.payload,
                "status": item.status,
                "created_at": item.created_at.isoformat() if item.created_at else None,
            }
            for item in pending
            if item.conversation_id == conversation.id
        ],
        "tool_trace": agent_result.get("tool_trace", []),
    }
