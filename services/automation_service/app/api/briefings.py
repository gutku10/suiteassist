"""Briefing settings, history, and manual run endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_user_id
from app.db import get_db
from app.schemas.briefing import (
    BriefingResponse,
    BriefingSettingsResponse,
    BriefingSettingsUpdate,
    JobExecutionResponse,
    RunBriefingRequest,
    RunBriefingResponse,
)
from app.services import briefing_service, settings_service
from app.services.briefing_service import BriefingError
from app.services.scheduler import reschedule_user_briefing

router = APIRouter(prefix="/api/v1", tags=["briefings"])


@router.get("/briefing-settings", response_model=BriefingSettingsResponse)
def get_briefing_settings(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> BriefingSettingsResponse:
    settings_service.ensure_default_settings(db)
    row = settings_service.get_setting(db, user_id)
    if row is None:
        row = settings_service.upsert_setting(db, user_id=user_id)
    return BriefingSettingsResponse.model_validate(row, from_attributes=True)


@router.put("/briefing-settings", response_model=BriefingSettingsResponse)
def update_briefing_settings(
    payload: BriefingSettingsUpdate,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> BriefingSettingsResponse:
    row = settings_service.upsert_setting(
        db,
        user_id=user_id,
        timezone=payload.timezone,
        enabled=payload.enabled,
        send_hour=payload.send_hour,
        send_minute=payload.send_minute,
        send_to_email=payload.send_to_email,
    )
    reschedule_user_briefing(user_id)
    return BriefingSettingsResponse.model_validate(row, from_attributes=True)


@router.get("/briefings", response_model=list[BriefingResponse])
def list_briefings(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> list[BriefingResponse]:
    rows = briefing_service.list_briefings(db, user_id)
    return [BriefingResponse.model_validate(row, from_attributes=True) for row in rows]


@router.get("/briefings/{briefing_id}", response_model=BriefingResponse)
def get_briefing(
    briefing_id: int,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> BriefingResponse:
    row = briefing_service.get_briefing(db, user_id, briefing_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Briefing not found")
    return BriefingResponse.model_validate(row, from_attributes=True)


@router.get("/job-executions", response_model=list[JobExecutionResponse])
def list_job_executions(
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> list[JobExecutionResponse]:
    rows = briefing_service.list_job_executions(db, user_id)
    return [JobExecutionResponse.model_validate(row, from_attributes=True) for row in rows]


@router.post("/briefings/run", response_model=RunBriefingResponse)
def run_briefing(
    payload: RunBriefingRequest,
    user_id: str = Depends(require_user_id),
    db: Session = Depends(get_db),
) -> RunBriefingResponse:
    """Manual briefing generation for testing and demos."""
    try:
        result = briefing_service.generate_daily_briefing(
            db,
            user_id=user_id,
            force=payload.force,
        )
        return RunBriefingResponse.model_validate(result)
    except BriefingError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
