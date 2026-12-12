"""Tests for re-arming today's scheduled briefing after settings changes."""

from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from app.services import scheduler as scheduler_module


@pytest.fixture
def setting():
    return SimpleNamespace(
        user_id="user@example.com",
        timezone="Asia/Kolkata",
        enabled=True,
        send_hour=16,
        send_minute=2,
    )


@pytest.fixture
def settings_obj():
    return SimpleNamespace(briefing_hour=9, briefing_minute=0, scheduler_enabled=True)


def test_arm_upcoming_today_clears_lock(monkeypatch, setting, settings_obj):
    tz = ZoneInfo("Asia/Kolkata")
    now = datetime(2026, 12, 12, 16, 0, tzinfo=tz)
    cleared = {"value": False}
    started = {"value": False}

    monkeypatch.setattr(
        scheduler_module,
        "_today_send_window",
        lambda s, settings: (
            now,
            datetime(2026, 12, 12, 16, 2, tzinfo=tz),
            datetime(2026, 12, 12, 16, 3, tzinfo=tz),
        ),
    )
    monkeypatch.setattr(scheduler_module, "SessionLocal", lambda: SimpleNamespace(close=lambda: None))
    monkeypatch.setattr(
        scheduler_module.briefing_service,
        "clear_todays_execution_lock",
        lambda db, user_id, timezone_name: cleared.update(value=True) or True,
    )
    monkeypatch.setattr(
        scheduler_module.threading,
        "Thread",
        lambda *args, **kwargs: started.update(value=True) or SimpleNamespace(start=lambda: None),
    )

    status = scheduler_module.arm_todays_scheduled_send(setting, settings_obj)
    assert status == "armed_today"
    assert cleared["value"] is True
    assert started["value"] is False


def test_arm_during_send_minute_runs_catchup(monkeypatch, setting, settings_obj):
    tz = ZoneInfo("Asia/Kolkata")
    now = datetime(2026, 12, 12, 16, 2, 20, tzinfo=tz)
    started = {"value": False}

    monkeypatch.setattr(
        scheduler_module,
        "_today_send_window",
        lambda s, settings: (
            now,
            datetime(2026, 12, 12, 16, 2, tzinfo=tz),
            datetime(2026, 12, 12, 16, 3, tzinfo=tz),
        ),
    )
    monkeypatch.setattr(scheduler_module, "SessionLocal", lambda: SimpleNamespace(close=lambda: None))
    monkeypatch.setattr(
        scheduler_module.briefing_service,
        "clear_todays_execution_lock",
        lambda db, user_id, timezone_name: True,
    )

    class FakeThread:
        def __init__(self, *args, **kwargs):
            started["value"] = True

        def start(self):
            return None

    monkeypatch.setattr(scheduler_module.threading, "Thread", FakeThread)

    status = scheduler_module.arm_todays_scheduled_send(setting, settings_obj)
    assert status == "catchup_now"
    assert started["value"] is True


def test_arm_past_send_time_waits_until_tomorrow(monkeypatch, setting, settings_obj):
    tz = ZoneInfo("Asia/Kolkata")
    now = datetime(2026, 12, 12, 16, 5, tzinfo=tz)
    cleared = {"value": False}

    monkeypatch.setattr(
        scheduler_module,
        "_today_send_window",
        lambda s, settings: (
            now,
            datetime(2026, 12, 12, 16, 2, tzinfo=tz),
            datetime(2026, 12, 12, 16, 3, tzinfo=tz),
        ),
    )
    monkeypatch.setattr(
        scheduler_module.briefing_service,
        "clear_todays_execution_lock",
        lambda db, user_id, timezone_name: cleared.update(value=True) or True,
    )

    status = scheduler_module.arm_todays_scheduled_send(setting, settings_obj)
    assert status == "next_tomorrow"
    assert cleared["value"] is False


def test_today_send_window_uses_setting_clock(setting, settings_obj):
    now, send_at, send_end = scheduler_module._today_send_window(setting, settings_obj)
    assert send_at.hour == 16
    assert send_at.minute == 2
    assert send_end - send_at == timedelta(minutes=1)
    assert now.tzinfo is not None
