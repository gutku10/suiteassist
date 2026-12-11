"""Briefing settings helpers."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.models.briefing import BriefingSetting


def ensure_default_settings(db: Session, settings: Settings | None = None) -> list[BriefingSetting]:
    settings = settings or get_settings()
    rows: list[BriefingSetting] = []
    for user_id in settings.default_user_id_list:
        row = db.scalar(select(BriefingSetting).where(BriefingSetting.user_id == user_id))
        if row is None:
            row = BriefingSetting(
                user_id=user_id,
                timezone=settings.default_timezone,
                enabled=True,
                send_hour=settings.briefing_hour,
                send_minute=settings.briefing_minute,
            )
            db.add(row)
            db.commit()
            db.refresh(row)
        rows.append(row)
    return rows


def get_setting(db: Session, user_id: str) -> BriefingSetting | None:
    return db.scalar(select(BriefingSetting).where(BriefingSetting.user_id == user_id))


def upsert_setting(
    db: Session,
    *,
    user_id: str,
    timezone: str | None = None,
    enabled: bool | None = None,
    send_hour: int | None = None,
    send_minute: int | None = None,
    send_to_email: str | None = None,
    settings: Settings | None = None,
) -> BriefingSetting:
    settings = settings or get_settings()
    row = get_setting(db, user_id)
    if row is None:
        row = BriefingSetting(
            user_id=user_id,
            timezone=timezone or settings.default_timezone,
            enabled=True if enabled is None else enabled,
            send_hour=settings.briefing_hour if send_hour is None else send_hour,
            send_minute=settings.briefing_minute if send_minute is None else send_minute,
            send_to_email=send_to_email,
        )
        db.add(row)
    else:
        if timezone is not None:
            row.timezone = timezone
        if enabled is not None:
            row.enabled = enabled
        if send_hour is not None:
            row.send_hour = send_hour
        if send_minute is not None:
            row.send_minute = send_minute
        if send_to_email is not None:
            row.send_to_email = send_to_email
    db.commit()
    db.refresh(row)
    return row


def list_enabled_settings(db: Session) -> list[BriefingSetting]:
    ensure_default_settings(db)
    return list(db.scalars(select(BriefingSetting).where(BriefingSetting.enabled.is_(True))))
