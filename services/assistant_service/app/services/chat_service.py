"""Orchestrate a chat turn: persist messages, run agent, return approvals."""

from __future__ import annotations

import logging
import re

from sqlalchemy.orm import Session

from app.agent.graph import run_agent
from app.clients.memory_client import MemoryClient, MemoryServiceError
from app.config import get_settings
from app.models.conversation import AgentRun, PendingApproval
from app.services import approval_service, conversation_service
from app.services.slash_commands import parse_slash_command, run_slash_command

logger = logging.getLogger(__name__)

_QUEUED_CLAIM = re.compile(
    r"\b(queued|approval_id|already queued|pending approval|approve/reject)\b",
    re.IGNORECASE,
)
_REQUEST_TOOLS = {
    "request_send_email",
    "request_trash_email",
    "request_create_calendar_event",
    "request_update_calendar_event",
    "request_delete_calendar_event",
}


class ChatServiceError(RuntimeError):
    """Raised for chat orchestration failures."""


def _serialize_pending(items: list[PendingApproval]) -> list[dict]:
    return [
        {
            "id": item.id,
            "action_type": item.action_type,
            "payload": item.payload,
            "status": item.status,
            "conversation_id": item.conversation_id,
            "created_at": item.created_at.isoformat() if item.created_at else None,
        }
        for item in items
    ]


def _correct_hallucinated_approval_claim(
    content: str,
    *,
    tool_trace: list[str],
    pending_for_conversation: list[PendingApproval],
) -> str:
    """Stop the model from saying it queued an action when no approval exists."""
    used_request_tool = any(name in _REQUEST_TOOLS for name in tool_trace)
    if used_request_tool or pending_for_conversation:
        return content
    if not _QUEUED_CLAIM.search(content or ""):
        return content
    return (
        "I still need to queue that action for your approval. "
        "Please ask me again to schedule/send it — I will call the approval tool so "
        "Approve/Reject buttons appear in chat and under Approvals."
    )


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
            "pending_approvals": _serialize_pending(pending),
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

    pending = approval_service.list_pending(db, user_id)
    pending_here = [item for item in pending if item.conversation_id == conversation.id]
    reply_text = _correct_hallucinated_approval_claim(
        agent_result["content"],
        tool_trace=list(agent_result.get("tool_trace") or []),
        pending_for_conversation=pending_here,
    )

    assistant_message = conversation_service.add_message(
        db,
        conversation.id,
        "assistant",
        reply_text,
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
            extract_text = f"User: {message}\nAssistant: {reply_text}"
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
        "pending_approvals": _serialize_pending(pending),
        "tool_trace": agent_result.get("tool_trace", []),
        "extracted_memories": extracted_memories,
    }
