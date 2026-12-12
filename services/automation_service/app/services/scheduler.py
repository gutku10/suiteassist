"""Single-process APScheduler for daily briefings."""

from __future__ import annotations

import logging
import threading
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import Settings, get_settings
from app.db import SessionLocal
from app.models.briefing import BriefingSetting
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


def _job_id(user_id: str) -> str:
    return f"daily_briefing:{user_id}"


def _send_clock(setting: BriefingSetting, settings: Settings) -> tuple[int, int]:
    hour = (
        settings.briefing_hour
        if getattr(setting, "send_hour", None) is None
        else int(setting.send_hour)
    )
    minute = (
        settings.briefing_minute
        if getattr(setting, "send_minute", None) is None
        else int(setting.send_minute)
    )
    return hour, minute


def _today_send_window(setting: BriefingSetting, settings: Settings) -> tuple[datetime, datetime, datetime]:
    """Return (now, today's send minute start, minute end) in the user's timezone."""
    hour, minute = _send_clock(setting, settings)
    tz = ZoneInfo(setting.timezone)
    now = datetime.now(tz)
    send_at = datetime.combine(now.date(), time(hour=hour, minute=minute), tzinfo=tz)
    return now, send_at, send_at + timedelta(minutes=1)


def arm_todays_scheduled_send(setting: BriefingSetting, settings: Settings | None = None) -> str:
    """
    After settings save: allow today's cron to fire when the send time is still ahead,
    and catch up immediately when the user saves during the send minute.
    """
    settings = settings or get_settings()
    now, send_at, send_end = _today_send_window(setting, settings)

    if now >= send_end:
        return "next_tomorrow"

    db = SessionLocal()
    try:
        briefing_service.clear_todays_execution_lock(db, setting.user_id, setting.timezone)
    finally:
        db.close()

    if send_at <= now < send_end:
        threading.Thread(
            target=_run_for_user,
            args=(setting.user_id,),
            name=f"briefing-catchup:{setting.user_id}",
            daemon=True,
        ).start()
        logger.info(
            "Armed catch-up briefing for user_id=%s (saved during send minute %02d:%02d)",
            setting.user_id,
            send_at.hour,
            send_at.minute,
        )
        return "catchup_now"

    logger.info(
        "Armed today's scheduled briefing user_id=%s for %02d:%02d %s",
        setting.user_id,
        send_at.hour,
        send_at.minute,
        setting.timezone,
    )
    return "armed_today"


def schedule_user_briefing(setting: BriefingSetting, settings: Settings | None = None) -> None:
    """Create or replace the cron job for one user from their stored send time."""
    global _scheduler
    settings = settings or get_settings()
    if _scheduler is None or not settings.scheduler_enabled:
        return

    hour, minute = _send_clock(setting, settings)
    trigger = CronTrigger(
        hour=hour,
        minute=minute,
        timezone=ZoneInfo(setting.timezone),
    )
    _scheduler.add_job(
        _run_for_user,
        trigger=trigger,
        id=_job_id(setting.user_id),
        kwargs={"user_id": setting.user_id},
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=60,
    )
    logger.info(
        "Scheduled daily briefing user_id=%s at %02d:%02d %s",
        setting.user_id,
        hour,
        minute,
        setting.timezone,
    )


def unschedule_user_briefing(user_id: str) -> None:
    if _scheduler is None:
        return
    job_id = _job_id(user_id)
    if _scheduler.get_job(job_id):
        _scheduler.remove_job(job_id)
        logger.info("Removed daily briefing schedule user_id=%s", user_id)


def reschedule_user_briefing(user_id: str) -> str | None:
    """Refresh one user's job after settings change. Returns arming status when enabled."""
    db = SessionLocal()
    try:
        setting = settings_service.get_setting(db, user_id)
        if setting is None or not setting.enabled:
            unschedule_user_briefing(user_id)
            return None
        schedule_user_briefing(setting)
        return arm_todays_scheduled_send(setting)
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
    _scheduler = scheduler
    db = SessionLocal()
    try:
        enabled = settings_service.list_enabled_settings(db)
        for setting in enabled:
            schedule_user_briefing(setting, settings)
    finally:
        db.close()

    scheduler.start()
    logger.info("APScheduler started at %s", datetime.utcnow().isoformat())
    return scheduler


def shutdown_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
