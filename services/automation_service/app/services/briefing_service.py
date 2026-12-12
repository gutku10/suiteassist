"""Daily briefing orchestration with duplicate-safe execution records."""

from __future__ import annotations

import logging
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clients.google_client import GoogleClient, GoogleServiceError
from app.clients.memory_client import MemoryClient, MemoryServiceError
from app.config import Settings, get_settings
from app.models.briefing import Briefing, JobExecution
from app.services import settings_service
from app.services.briefing_generator import build_briefing_body, build_briefing_subject
from app.services.email_html import markdown_to_email_html
from app.services.prioritization import prioritize_emails, prioritize_events

logger = logging.getLogger(__name__)

JOB_NAME = "daily_briefing"


class BriefingError(RuntimeError):
    pass


def local_today(timezone_name: str) -> date:
    return datetime.now(ZoneInfo(timezone_name)).date()


def day_bounds_utc(run_date: date, timezone_name: str) -> tuple[str, str]:
    tz = ZoneInfo(timezone_name)
    start_local = datetime.combine(run_date, time.min, tzinfo=tz)
    end_local = datetime.combine(run_date, time.max, tzinfo=tz)
    return (
        start_local.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        end_local.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
    )


def _begin_execution(
    db: Session,
    user_id: str,
    run_date: date,
    *,
    force: bool = False,
) -> JobExecution | None:
    """
    Claim today's execution row.

    Returns None when a successful/running execution already exists (unless force=True).
    """
    existing = db.scalar(
        select(JobExecution).where(
            JobExecution.job_name == JOB_NAME,
            JobExecution.user_id == user_id,
            JobExecution.run_date == run_date,
        )
    )
    if existing:
        if existing.status in {"running", "succeeded"} and not force:
            return None
        existing.status = "running"
        existing.error = None
        existing.finished_at = None
        db.commit()
        db.refresh(existing)
        return existing

    execution = JobExecution(
        job_name=JOB_NAME,
        user_id=user_id,
        run_date=run_date,
        status="running",
    )
    db.add(execution)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(execution)
    return execution


def _finish_execution(db: Session, execution: JobExecution, *, status: str, error: str | None = None) -> None:
    execution.status = status
    execution.error = error
    execution.finished_at = datetime.now(timezone.utc)
    db.commit()


def clear_todays_execution_lock(db: Session, user_id: str, timezone_name: str) -> bool:
    """
    Drop today's duplicate-protection row so a newly scheduled send can still fire.

    Used when the user changes send time to a slot that is still upcoming (or current)
    today — e.g. after a manual Run now earlier in the day.
    """
    run_date = local_today(timezone_name)
    existing = db.scalar(
        select(JobExecution).where(
            JobExecution.job_name == JOB_NAME,
            JobExecution.user_id == user_id,
            JobExecution.run_date == run_date,
        )
    )
    if existing is None:
        return False
    db.delete(existing)
    db.commit()
    logger.info(
        "Cleared today's briefing lock user_id=%s run_date=%s prior_status=%s",
        user_id,
        run_date.isoformat(),
        existing.status,
    )
    return True


def generate_daily_briefing(
    db: Session,
    *,
    user_id: str,
    force: bool = False,
    settings: Settings | None = None,
) -> dict:
    """
    Generate and email today's briefing for a user.

    force=True bypasses duplicate protection for demos/manual runs by creating a new
    execution keyed to a synthetic failed/replaced prior row.
    """
    settings = settings or get_settings()
    setting = settings_service.get_setting(db, user_id)
    if setting is None:
        settings_service.ensure_default_settings(db, settings)
        setting = settings_service.get_setting(db, user_id)
    if setting is None or not setting.enabled:
        raise BriefingError("Briefing is disabled for this user")

    run_date = local_today(setting.timezone)
    execution = _begin_execution(db, user_id, run_date, force=force)
    if execution is None:
        existing_briefing = db.scalar(
            select(Briefing)
            .where(Briefing.user_id == user_id, Briefing.run_date == run_date)
            .order_by(Briefing.created_at.desc())
        )
        return {
            "status": "skipped",
            "reason": "already_ran",
            "run_date": run_date.isoformat(),
            "briefing_id": existing_briefing.id if existing_briefing else None,
        }

    google = GoogleClient(user_id, settings)
    memory = MemoryClient(user_id, settings)

    try:
        connection = google.status()
        if not connection.get("connected"):
            raise BriefingError("Google account is not connected")

        time_min, time_max = day_bounds_utc(run_date, setting.timezone)
        events_payload = google.list_events(time_min=time_min, time_max=time_max)
        events = events_payload.get("items") or []

        # Prefer unread/important mail from the last day.
        email_list = google.search_emails(
            query="newer_than:1d (is:important OR is:unread) -category:promotions -category:social",
            max_results=12,
        )
        message_refs = email_list.get("messages") or []
        emails: list[dict] = []
        for ref in message_refs[:10]:
            try:
                emails.append(google.get_email(ref["id"]))
            except GoogleServiceError:
                continue

        try:
            memories = (memory.list_memories(query="preferences meetings email priorities", limit=20)).get(
                "items", []
            )
        except MemoryServiceError:
            memories = []

        ranked_events = prioritize_events(events, memories)
        ranked_emails = prioritize_emails(emails, memories)
        subject = build_briefing_subject(run_date)
        body = build_briefing_body(
            run_date=run_date,
            events=ranked_events,
            emails=ranked_emails,
            memories=memories,
            settings=settings,
        )

        recipient = setting.send_to_email or connection.get("google_email")
        if not recipient:
            raise BriefingError("No recipient email available for briefing")

        send_result = google.send_email(
            to=[recipient],
            subject=subject,
            body=body,
            html_body=markdown_to_email_html(body),
        )
        briefing = Briefing(
            user_id=user_id,
            run_date=run_date,
            subject=subject,
            body=body,
            email_message_id=send_result.get("id"),
            payload={
                "events_count": len(ranked_events),
                "emails_count": len(ranked_emails),
                "memories_count": len(memories),
                "recipient": recipient,
            },
        )
        db.add(briefing)
        db.commit()
        db.refresh(briefing)
        _finish_execution(db, execution, status="succeeded")
        return {
            "status": "succeeded",
            "run_date": run_date.isoformat(),
            "briefing_id": briefing.id,
            "subject": subject,
            "recipient": recipient,
            "email_message_id": briefing.email_message_id,
        }
    except Exception as exc:  # noqa: BLE001
        logger.exception("Daily briefing failed for user_id=%s", user_id)
        _finish_execution(db, execution, status="failed", error=str(exc))
        raise BriefingError(str(exc)) from exc


def list_briefings(db: Session, user_id: str, limit: int = 20) -> list[Briefing]:
    return list(
        db.scalars(
            select(Briefing)
            .where(Briefing.user_id == user_id)
            .order_by(Briefing.created_at.desc())
            .limit(limit)
        )
    )


def get_briefing(db: Session, user_id: str, briefing_id: int) -> Briefing | None:
    return db.scalar(
        select(Briefing).where(Briefing.id == briefing_id, Briefing.user_id == user_id)
    )


def list_job_executions(db: Session, user_id: str, limit: int = 20) -> list[JobExecution]:
    return list(
        db.scalars(
            select(JobExecution)
            .where(JobExecution.user_id == user_id)
            .order_by(JobExecution.created_at.desc())
            .limit(limit)
        )
    )
