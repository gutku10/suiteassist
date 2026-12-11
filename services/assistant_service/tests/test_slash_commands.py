"""Slash command parser and formatters."""

from datetime import date
from types import SimpleNamespace

from app.services import slash_commands


def test_parse_summary_defaults_today():
    today = date(2026, 12, 11)
    cmd = slash_commands.parse_slash_command("/summary", today=today)
    assert cmd is not None
    assert cmd.name == "summary"
    assert cmd.target_day == today


def test_parse_gmail_and_calendar_with_day_args():
    today = date(2026, 12, 11)
    assert slash_commands.parse_slash_command("/gmail", today=today).name == "gmail"
    assert (
        slash_commands.parse_slash_command("/gmail tomorrow", today=today).target_day
        == date(2026, 12, 12)
    )
    assert (
        slash_commands.parse_slash_command("/calendar yesterday", today=today).target_day
        == date(2026, 12, 10)
    )
    assert (
        slash_commands.parse_slash_command("/summary 2026-12-15", today=today).target_day
        == date(2026, 12, 15)
    )
    assert (
        slash_commands.parse_slash_command("/calender monday", today=today).target_day
        == date(2026, 12, 14)
    )


def test_parse_important_flag():
    today = date(2026, 12, 11)
    cmd = slash_commands.parse_slash_command("/summary important", today=today)
    assert cmd is not None
    assert cmd.name == "summary"
    assert cmd.important_only is True
    assert cmd.target_day == today

    cmd2 = slash_commands.parse_slash_command("/gmail tomorrow important", today=today)
    assert cmd2 is not None
    assert cmd2.name == "gmail"
    assert cmd2.important_only is True
    assert cmd2.target_day == date(2026, 12, 12)


def test_parse_unknown_slash_is_help():
    cmd = slash_commands.parse_slash_command("/foo")
    assert cmd is not None
    assert cmd.name == "help"


def test_parse_bad_day_is_help():
    cmd = slash_commands.parse_slash_command("/calendar nope")
    assert cmd is not None
    assert cmd.name == "help"


def test_parse_non_slash_returns_none():
    assert slash_commands.parse_slash_command("what meetings today?") is None
    assert slash_commands.parse_slash_command("") is None


def test_resolve_day_token_variants():
    today = date(2026, 12, 11)
    assert slash_commands.resolve_day_token("today", today=today) == today
    assert slash_commands.resolve_day_token("tomorrow", today=today) == date(2026, 12, 12)
    assert slash_commands.resolve_day_token("2026-12-01", today=today) == date(2026, 12, 1)
    assert slash_commands.resolve_day_token("not-a-day", today=today) is None


def test_format_calendar_brief_lists_events():
    payload = {
        "items": [
            {
                "summary": "SuiteAssist sync",
                "start": {"dateTime": "2026-12-12T16:00:00+05:30"},
                "end": {"dateTime": "2026-12-12T16:30:00+05:30"},
                "location": "SuiteAssist",
                "attendees": [{"email": "guest@example.com"}],
            }
        ]
    }
    text = slash_commands._format_calendar_brief(date(2026, 12, 12), payload)
    assert "SuiteAssist sync" in text
    assert "guest@example.com" in text
    assert "SuiteAssist" in text


def test_format_calendar_brief_surfaces_declined_rsvp():
    payload = {
        "items": [
            {
                "summary": "Design review",
                "start": {"dateTime": "2026-12-12T11:00:00+05:30"},
                "end": {"dateTime": "2026-12-12T11:30:00+05:30"},
                "attendees": [
                    {"email": "me@example.com", "organizer": True, "self": True, "responseStatus": "accepted"},
                    {"email": "alice@example.com", "responseStatus": "accepted"},
                    {"email": "bob@example.com", "responseStatus": "declined"},
                    {"email": "cara@example.com", "responseStatus": "tentative"},
                ],
            }
        ]
    }
    text = slash_commands._format_calendar_brief(date(2026, 12, 12), payload)
    assert "alice@example.com (accepted)" in text
    assert "bob@example.com (declined)" in text
    assert "Declined: bob@example.com" in text
    assert "Tentative: cara@example.com" in text
    assert "me@example.com" not in text


def test_event_importance_boosts_declines():
    declined = {
        "summary": "Sync",
        "attendees": [{"email": "guest@example.com", "responseStatus": "declined"}],
    }
    plain = {"summary": "Sync", "attendees": [{"email": "guest@example.com"}]}
    assert slash_commands._event_importance_score(declined, []) > slash_commands._event_importance_score(
        plain, []
    )


def test_email_importance_boosts_rsvp_reply_subjects():
    declined_mail = {
        "subject": "Declined: Design review",
        "from": "bob@example.com",
        "snippet": "Bob has declined this invitation",
        "labelIds": ["UNREAD"],
    }
    noise = {
        "subject": "Newsletter",
        "from": "news@example.com",
        "snippet": "This week",
        "labelIds": ["UNREAD"],
    }
    assert slash_commands._email_importance_score(declined_mail, []) >= 4
    assert slash_commands._email_importance_score(declined_mail, []) > slash_commands._email_importance_score(
        noise, []
    )


def test_run_slash_help_mentions_gmail():
    reply = slash_commands.run_slash_command(
        "demo-user",
        slash_commands.SlashCommand(name="help", raw="/unknown"),
    )
    assert "/summary" in reply
    assert "/gmail" in reply
    assert "/calendar" in reply


def test_run_calendar_when_disconnected(monkeypatch):
    class FakeGoogle:
        def __init__(self, user_id):
            self.user_id = user_id

        def status(self):
            return {"connected": False}

    monkeypatch.setattr(slash_commands, "GoogleClient", FakeGoogle)
    reply = slash_commands.run_slash_command(
        "demo-user",
        slash_commands.SlashCommand(
            name="calendar",
            target_day=date(2026, 12, 11),
            raw="/calendar",
        ),
    )
    assert "Connect Gmail and Calendar" in reply


def test_run_gmail_formats_messages(monkeypatch):
    class FakeGoogle:
        def __init__(self, user_id):
            self.user_id = user_id

        def status(self):
            return {"connected": True}

        def search_emails(self, **kwargs):
            assert "after:2026/12/11" in kwargs["query"]
            return {"messages": [{"id": "m1"}]}

        def get_email(self, message_id):
            return {"id": message_id, "subject": "Hello", "from": "a@example.com"}

    monkeypatch.setattr(slash_commands, "GoogleClient", FakeGoogle)
    reply = slash_commands.run_slash_command(
        "demo-user",
        slash_commands.SlashCommand(
            name="gmail",
            target_day=date(2026, 12, 11),
            raw="/gmail",
        ),
    )
    assert "Gmail" in reply
    assert "Hello" in reply


def test_run_summary_important_filters_noise(monkeypatch):
    class FakeGoogle:
        def __init__(self, user_id):
            self.user_id = user_id

        def status(self):
            return {"connected": True}

        def list_events(self, **kwargs):
            return {
                "items": [
                    {
                        "summary": "Lunch",
                        "start": {"dateTime": "2026-12-11T12:00:00+05:30"},
                        "end": {"dateTime": "2026-12-11T12:30:00+05:30"},
                        "attendees": [],
                    },
                    {
                        "summary": "Investor board review",
                        "start": {"dateTime": "2026-12-11T16:00:00+05:30"},
                        "end": {"dateTime": "2026-12-11T17:00:00+05:30"},
                        "attendees": [{"email": "a@b.com"}, {"email": "c@d.com"}],
                    },
                ]
            }

        def search_emails(self, **kwargs):
            assert "is:important" in kwargs["query"]
            return {"messages": [{"id": "m1"}, {"id": "m2"}]}

        def get_email(self, message_id):
            if message_id == "m1":
                return {
                    "id": "m1",
                    "subject": "Board prep",
                    "from": "ceo@example.com",
                    "labelIds": ["IMPORTANT", "INBOX"],
                }
            return {
                "id": "m2",
                "subject": "Newsletter",
                "from": "news@example.com",
                "labelIds": ["INBOX"],
            }

    class FakeMemory:
        def __init__(self, user_id):
            self.user_id = user_id

        def list_memories(self, **kwargs):
            return {"items": [{"content": "Cares about investor updates"}]}

    monkeypatch.setattr(slash_commands, "GoogleClient", FakeGoogle)
    monkeypatch.setattr(slash_commands, "MemoryClient", FakeMemory)
    reply = slash_commands.run_slash_command(
        "demo-user",
        slash_commands.SlashCommand(
            name="summary",
            target_day=date(2026, 12, 11),
            important_only=True,
            raw="/summary important",
        ),
    )
    assert "Important day summary" in reply
    assert "Investor board review" in reply
    assert "Lunch" not in reply
    assert "Board prep" in reply
    assert "Newsletter" not in reply


def test_handle_chat_slash_skips_agent(monkeypatch):
    from app.services import chat_service

    calls = {"agent": 0}

    class FakeConversation:
        id = 11

    class FakeDB:
        def add(self, obj):
            return None

        def commit(self):
            return None

    monkeypatch.setattr(
        chat_service,
        "get_settings",
        lambda: SimpleNamespace(openai_api_key="", openai_base_url=""),
    )
    monkeypatch.setattr(
        chat_service.conversation_service,
        "create_conversation",
        lambda db, user_id: FakeConversation(),
    )
    monkeypatch.setattr(
        chat_service.conversation_service,
        "list_messages",
        lambda db, conversation_id, user_id: [],
    )

    def add_message(db, conversation_id, role, content):
        return SimpleNamespace(
            id=99 if role == "assistant" else 1,
            conversation_id=conversation_id,
            role=role,
            content=content,
            created_at=None,
        )

    monkeypatch.setattr(chat_service.conversation_service, "add_message", add_message)
    monkeypatch.setattr(
        chat_service,
        "run_slash_command",
        lambda user_id, command: "## Calendar — Today\n\nNo events scheduled.",
    )
    monkeypatch.setattr(chat_service.approval_service, "list_pending", lambda db, user_id: [])

    def fake_agent(**kwargs):
        calls["agent"] += 1
        return {"content": "should not run", "tool_trace": [], "iterations": 1}

    monkeypatch.setattr(chat_service, "run_agent", fake_agent)

    result = chat_service.handle_chat(FakeDB(), user_id="demo-user", message="/calendar")
    assert calls["agent"] == 0
    assert "Calendar" in result["message"].content
    assert result["tool_trace"] == ["slash:calendar"]
    assert result["extracted_memories"] == []
