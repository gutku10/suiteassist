"""Prioritize meetings and emails using memory preferences."""

from __future__ import annotations

from typing import Any


def _memory_terms(memories: list[dict[str, Any]]) -> list[str]:
    terms: list[str] = []
    for item in memories:
        content = str(item.get("content", "")).lower()
        for token in content.replace(",", " ").split():
            cleaned = "".join(ch for ch in token if ch.isalnum() or ch in {"@", ".", "-", "_"})
            if len(cleaned) >= 4:
                terms.append(cleaned)
    return terms


def prioritize_events(events: list[dict[str, Any]], memories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    terms = _memory_terms(memories)
    scored: list[tuple[int, dict[str, Any]]] = []
    for event in events:
        score = 0
        blob = " ".join(
            [
                str(event.get("summary", "")),
                str(event.get("description", "")),
                str(event.get("location", "")),
            ]
        ).lower()
        attendees = event.get("attendees") or []
        if attendees:
            score += 2
        # Declines/tentatives need attention — raise the meeting in the briefing.
        if isinstance(attendees, list):
            for item in attendees:
                if not isinstance(item, dict):
                    continue
                status = str(item.get("responseStatus") or "").strip().lower()
                if status == "declined":
                    score += 4
                elif status == "tentative":
                    score += 2
        for term in terms:
            if term in blob:
                score += 3
        if any(word in blob for word in ("interview", "board", "investor", "launch", "1:1", "one-on-one")):
            score += 2
        scored.append((score, event))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [event for _, event in scored]


def prioritize_emails(messages: list[dict[str, Any]], memories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    terms = _memory_terms(memories)
    scored: list[tuple[int, dict[str, Any]]] = []
    for message in messages:
        score = 0
        label_ids = set(message.get("labelIds") or [])
        if "IMPORTANT" in label_ids:
            score += 3
        if "UNREAD" in label_ids:
            score += 1
        snippet = str(message.get("snippet", ""))
        subject = ""
        payload = message.get("payload") or {}
        headers = payload.get("headers") or []
        for header in headers:
            if header.get("name", "").lower() == "subject":
                subject = str(header.get("value", ""))
        blob = f"{subject} {snippet}".lower()
        for term in terms:
            if term in blob:
                score += 2
        scored.append(
            (
                score,
                {
                    **message,
                    "_subject": subject or "(no subject)",
                    "_snippet": snippet.strip(),
                },
            )
        )
    scored.sort(key=lambda item: item[0], reverse=True)
    return [message for _, message in scored]
