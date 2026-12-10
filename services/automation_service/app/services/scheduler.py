"""Single-process APScheduler for daily briefings."""

from __future__ import annotations

import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import Settings, get_settings
from app.db import SessionLocal
from app.services import briefing_service, settings_service

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler | None = None


def _run_for_user(user_id: str) -> None:
    db = SessionLocal()
    try:
        result = briefing_service.generate_daily_briefing(db, user_id=user_id, force=False)
        logger.info("Scheduled briefing result user_id=%s result=%s", user_id, result.get("status"))
    except Exception:  # noqa: BLE001
        logger.exception("Scheduled briefing failed user_id=%s", user_id)
    finally:
        db.close()


def start_scheduler(settings: Settings | None = None) -> BackgroundScheduler | None:
    """Start one background scheduler instance for enabled users."""
    global _scheduler
    settings = settings or get_settings()
    if not settings.scheduler_enabled:
        logger.info("Scheduler disabled by configuration")
        return None
    if _scheduler is not None:
        return _scheduler

    scheduler = BackgroundScheduler(timezone="UTC")
    db = SessionLocal()
    try:
        enabled = settings_service.list_enabled_settings(db)
        for setting in enabled:
            trigger = CronTrigger(
                hour=settings.briefing_hour,
                minute=settings.briefing_minute,
                timezone=ZoneInfo(setting.timezone),
            )
            job_id = f"daily_briefing:{setting.user_id}"
            scheduler.add_job(
                _run_for_user,
                trigger=trigger,
                id=job_id,
                kwargs={"user_id": setting.user_id},
                replace_existing=True,
                max_instances=1,
                coalesce=True,
            )
            logger.info(
                "Scheduled daily briefing user_id=%s at %02d:%02d %s",
                setting.user_id,
                settings.briefing_hour,
                settings.briefing_minute,
                setting.timezone,
            )
    finally:
        db.close()

    scheduler.start()
    _scheduler = scheduler
    logger.info("APScheduler started at %s", datetime.utcnow().isoformat())
    return scheduler


def shutdown_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
