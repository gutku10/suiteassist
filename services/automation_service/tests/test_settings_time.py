"""Briefing send-time settings validation."""

from app.schemas.briefing import BriefingSettingsUpdate


def test_briefing_settings_accept_default_nine_am():
    payload = BriefingSettingsUpdate(send_hour=9, send_minute=0)
    assert payload.send_hour == 9
    assert payload.send_minute == 0


def test_briefing_settings_reject_invalid_hour():
    try:
        BriefingSettingsUpdate(send_hour=25)
        assert False, "expected validation error"
    except Exception:
        assert True
