"""Workspace id availability checks (prevent shared username / chat bleed)."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.models.conversation import Conversation, PendingApproval

router = APIRouter(prefix="/api/v1/workspaces", tags=["workspaces"])


class WorkspaceAvailability(BaseModel):
    workspace_id: str
    available: bool
    reason: str | None = None
    conversation_count: int = 0
    approval_count: int = 0


@router.get("/availability", response_model=WorkspaceAvailability)
def workspace_availability(
    workspace_id: str = Query(..., min_length=1, max_length=128),
    current_user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> WorkspaceAvailability:
    """
    Report whether a workspace id is free to claim.

    The caller's current id is always considered available (keeping your own id).
    Any other id that already has conversations or approvals is taken.
    """
    candidate = workspace_id.strip()
    if not candidate:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="workspace_id is required")

    if candidate == current_user_id.strip():
        return WorkspaceAvailability(workspace_id=candidate, available=True, reason="current")

    conversation_count = db.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.user_id == candidate)
    ) or 0
    approval_count = db.scalar(
        select(func.count()).select_from(PendingApproval).where(PendingApproval.user_id == candidate)
    ) or 0

    if conversation_count > 0 or approval_count > 0:
        return WorkspaceAvailability(
            workspace_id=candidate,
            available=False,
            reason="already_exists",
            conversation_count=int(conversation_count),
            approval_count=int(approval_count),
        )

    return WorkspaceAvailability(workspace_id=candidate, available=True)
