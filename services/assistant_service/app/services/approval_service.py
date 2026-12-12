"""Human-in-the-loop approval queue and execution."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.clients.google_client import GoogleClient
from app.models.conversation import PendingApproval
from app.services.side_effect_validation import (
    SideEffectValidationError,
    require_action_type,
    validate_event_id,
)


class ApprovalError(ValueError):
    """Raised for invalid approval transitions."""



def queue_approval(
    db: Session,
    *,
    user_id: str,
    conversation_id: int | None,
    action_type: str,
    payload: dict,
) -> PendingApproval:
    action_type = require_action_type(action_type)
    if not isinstance(payload, dict) or not payload:
        raise ApprovalError("Approval payload must be a non-empty object")
    approval = PendingApproval(
        user_id=user_id,
        conversation_id=conversation_id,
        action_type=action_type,
        payload=payload,
        status="pending",
    )
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


def list_pending(db: Session, user_id: str) -> list[PendingApproval]:
    return list(
        db.scalars(
            select(PendingApproval)
            .where(PendingApproval.user_id == user_id, PendingApproval.status == "pending")
            .order_by(PendingApproval.created_at.desc())
        )
    )


def get_approval(db: Session, approval_id: int, user_id: str) -> PendingApproval:
    approval = db.scalar(
        select(PendingApproval).where(
            PendingApproval.id == approval_id,
            PendingApproval.user_id == user_id,
        )
    )
    if approval is None:
        raise ApprovalError("Approval not found")
    return approval


def reject_approval(db: Session, approval_id: int, user_id: str) -> PendingApproval:
    approval = get_approval(db, approval_id, user_id)
    if approval.status != "pending":
        raise ApprovalError(f"Approval is already {approval.status}")
    approval.status = "rejected"
    approval.resolved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(approval)
    return approval


def approve_and_execute(db: Session, approval_id: int, user_id: str) -> PendingApproval:
    """Execute a previously queued side-effecting Google action."""
    approval = get_approval(db, approval_id, user_id)
    if approval.status != "pending":
        raise ApprovalError(f"Approval is already {approval.status}")

    client = GoogleClient(user_id)
    payload = approval.payload
    action = approval.action_type

    if action == "send_email":
        result = client.send_email(payload)
    elif action == "trash_email":
        result = client.trash_email(payload["message_id"])
    elif action == "create_calendar_event":
        result = client.create_event(payload)
    elif action == "update_calendar_event":
        try:
            event_id = validate_event_id(str(payload.get("event_id") or ""))
        except SideEffectValidationError as exc:
            raise ApprovalError(str(exc)) from exc
        result = client.update_event(event_id, payload["event"])
    elif action == "delete_calendar_event":
        try:
            event_id = validate_event_id(str(payload.get("event_id") or ""))
        except SideEffectValidationError as exc:
            raise ApprovalError(str(exc)) from exc
        result = client.delete_event(event_id)
    else:
        raise ApprovalError(f"Unsupported action_type={action}")

    approval.status = "approved"
    approval.result = result
    approval.resolved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(approval)
    return approval
