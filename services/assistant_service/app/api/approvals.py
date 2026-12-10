"""Pending approval list/approve/reject endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.chat import ApprovalResponse
from app.services import approval_service
from app.services.approval_service import ApprovalError

router = APIRouter(prefix="/api/v1/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalResponse])
def list_approvals(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> list[ApprovalResponse]:
    rows = approval_service.list_pending(db, user_id)
    return [ApprovalResponse.model_validate(row, from_attributes=True) for row in rows]


@router.post("/{approval_id}/approve", response_model=ApprovalResponse)
def approve(
    approval_id: int,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> ApprovalResponse:
    try:
        row = approval_service.approve_and_execute(db, approval_id, user_id)
    except ApprovalError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return ApprovalResponse.model_validate(row, from_attributes=True)


@router.post("/{approval_id}/reject", response_model=ApprovalResponse)
def reject(
    approval_id: int,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> ApprovalResponse:
    try:
        row = approval_service.reject_approval(db, approval_id, user_id)
    except ApprovalError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ApprovalResponse.model_validate(row, from_attributes=True)
