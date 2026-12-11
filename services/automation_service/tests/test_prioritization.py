"""Prioritization helper tests."""

from app.services.prioritization import prioritize_emails, prioritize_events


def test_prioritize_events_prefers_memory_matches():
    memories = [{"content": "Investor updates are critical", "memory_type": "preference"}]
    events = [
        {"summary": "Lunch", "description": "", "attendees": []},
        {"summary": "Investor sync", "description": "Board prep", "attendees": [{"email": "a@b.com"}]},
    ]
    ranked = prioritize_events(events, memories)
    assert ranked[0]["summary"] == "Investor sync"


def test_prioritize_events_boosts_declined_guests():
    events = [
        {
            "summary": "Team standup",
            "description": "",
            "attendees": [{"email": "a@b.com", "responseStatus": "accepted"}],
        },
        {
            "summary": "Client call",
            "description": "",
            "attendees": [{"email": "client@x.com", "responseStatus": "declined"}],
        },
    ]
    ranked = prioritize_events(events, [])
    assert ranked[0]["summary"] == "Client call"


def test_prioritize_emails_boosts_important():
    memories = []
    emails = [
        {"snippet": "hello", "labelIds": ["UNREAD"], "payload": {"headers": [{"name": "Subject", "value": "Hi"}]}},
        {
            "snippet": "urgent",
            "labelIds": ["IMPORTANT", "UNREAD"],
            "payload": {"headers": [{"name": "Subject", "value": "Need decision"}]},
        },
    ]
    ranked = prioritize_emails(emails, memories)
    assert ranked[0]["_subject"] == "Need decision"
