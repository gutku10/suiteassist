"""Orchestrate a chat turn: persist messages, run agent, return approvals."""

from __future__ import annotations

from sqlalchemy.orm import Session

import logging

from app.agent.graph import run_agent
from app.clients.memory_client import MemoryClient, MemoryServiceError
from app.config import get_settings
from app.models.conversation import AgentRun
from app.services import approval_service, conversation_service
from app.services.slash_commands import parse_slash_command, run_slash_command

logger = logging.getLogger(__name__)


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
    slash = parse_slash_command(message)

    if slash is None and not settings.openai_api_key and not settings.openai_base_url:
        raise ChatServiceError(
            "No LLM configured. Set OPENAI_API_KEY, or OPENAI_BASE_URL for Ollama/Groq-compatible APIs."
        )

    if conversation_id is None:
        conversation = conversation_service.create_conversation(db, user_id)
    else:
        conversation = conversation_service.get_conversation(db, conversation_id, user_id)
        if conversation is None:
            raise ChatServiceError("Conversation not found")

    history_rows = conversation_service.list_messages(db, conversation.id, user_id)
    history = [{"role": row.role, "content": row.content} for row in history_rows]
    conversation_service.add_message(db, conversation.id, "user", message)

    if slash is not None:
        content = run_slash_command(user_id, slash)
        assistant_message = conversation_service.add_message(
            db,
            conversation.id,
            "assistant",
            content,
        )
        run = AgentRun(
            user_id=user_id,
            conversation_id=conversation.id,
            status="completed",
            iterations=0,
            error=None,
            tool_trace=[f"slash:{slash.name}"],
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
            "tool_trace": [f"slash:{slash.name}"],
            "extracted_memories": [],
        }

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

    extracted_memories = []
    if status == "completed":
        try:
            extract_text = f"User: {message}\nAssistant: {agent_result['content']}"
            extracted = MemoryClient(user_id, settings).extract_memories(
                text=extract_text,
                source="conversation",
                source_ref=f"conversation:{conversation.id}",
            )
            extracted_memories = extracted.get("items", [])
        except MemoryServiceError as exc:
            logger.warning("Memory extraction skipped: %s", exc)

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
        "extracted_memories": extracted_memories,
    }
