"""System prompt must include an authoritative current date for calendar questions."""

from datetime import datetime
from zoneinfo import ZoneInfo

from app.agent.graph import USER_TIMEZONE, build_system_prompt


def test_build_system_prompt_includes_current_local_date():
    now = datetime(2026, 12, 10, 21, 30, tzinfo=ZoneInfo(USER_TIMEZONE))
    prompt = build_system_prompt(
        now=now,
        google_name="Utkrisht",
        google_email="utkrishtagrawal@gmail.com",
    )
    assert "2026-12-10" in prompt
    assert USER_TIMEZONE in prompt
    assert "never invent or reuse an outdated year" in prompt
    assert "Utkrisht <utkrishtagrawal@gmail.com>" in prompt
    assert "[Your Name]" in prompt  # instruction text mentioning the ban

