"""Briefing template generator tests."""

from datetime import date

from app.services.briefing_generator import build_briefing_body, build_briefing_subject


def test_build_briefing_contains_sections(monkeypatch):
    from app.config import Settings

    settings = Settings(openai_api_key="", openai_base_url="")
    body = build_briefing_body(
        run_date=date(2026, 3, 11),
        events=[{"summary": "Standup", "start": {"dateTime": "2026-03-11T09:30:00+05:30"}}],
        emails=[{"_subject": "Budget", "_snippet": "Please review"}],
        memories=[{"memory_type": "preference", "content": "Prefers morning meetings"}],
        settings=settings,
    )
    assert "Top meetings" in body
    assert "## Top meetings" in body
    assert "Standup" in body
    assert "Budget" in body
    assert build_briefing_subject(date(2026, 3, 11)).startswith("SuiteAssist Daily Briefing")


def test_build_briefing_calls_out_declined_guests():
    from app.config import Settings

    settings = Settings(openai_api_key="", openai_base_url="")
    body = build_briefing_body(
        run_date=date(2026, 3, 11),
        events=[
            {
                "summary": "Design review",
                "start": {"dateTime": "2026-03-11T11:00:00+05:30"},
                "attendees": [
                    {"email": "alice@example.com", "responseStatus": "accepted"},
                    {"email": "bob@example.com", "responseStatus": "declined"},
                ],
            }
        ],
        emails=[],
        memories=[],
        settings=settings,
    )
    assert "Design review" in body
    assert "declined by bob@example.com" in body
