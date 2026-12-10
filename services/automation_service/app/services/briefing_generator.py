"""Build personalized daily briefing text."""

from __future__ import annotations

from datetime import date
from typing import Any

import httpx

from app.config import Settings, get_settings


def build_briefing_subject(run_date: date) -> str:
    return f"SuiteAssist Daily Briefing — {run_date.isoformat()}"


def build_briefing_body(
    *,
    run_date: date,
    events: list[dict[str, Any]],
    emails: list[dict[str, Any]],
    memories: list[dict[str, Any]],
    settings: Settings | None = None,
) -> str:
    settings = settings or get_settings()
    template = _template_body(run_date=run_date, events=events, emails=emails, memories=memories)
    if not settings.openai_api_key and not settings.openai_base_url:
        return template
    polished = _llm_polish(template, settings)
    return polished or template


def _template_body(
    *,
    run_date: date,
    events: list[dict[str, Any]],
    emails: list[dict[str, Any]],
    memories: list[dict[str, Any]],
) -> str:
    lines = [
        f"Good morning — here's your SuiteAssist briefing for {run_date.isoformat()}.",
        "",
        "Top meetings",
    ]
    if not events:
        lines.append("- No meetings found for today.")
    for event in events[:5]:
        start = (event.get("start") or {}).get("dateTime") or (event.get("start") or {}).get("date") or "?"
        summary = event.get("summary") or "(no title)"
        lines.append(f"- {start}: {summary}")

    lines.extend(["", "Important emails"])
    if not emails:
        lines.append("- No high-priority emails surfaced.")
    for email in emails[:5]:
        subject = email.get("_subject") or "(no subject)"
        snippet = (email.get("_snippet") or email.get("snippet") or "").strip()
        lines.append(f"- {subject}: {snippet[:140]}")

    lines.extend(["", "Preferences & context"])
    if not memories:
        lines.append("- No stored preferences yet.")
    for memory in memories[:5]:
        lines.append(f"- ({memory.get('memory_type', 'fact')}) {memory.get('content')}")

    lines.extend(["", "Have a focused day,", "SuiteAssist"])
    return "\n".join(lines)


def _llm_polish(template: str, settings: Settings) -> str | None:
    base = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key or 'ollama'}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.openai_model,
        "temperature": 0.3,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Rewrite the briefing to be concise, personalized, and executive-friendly. "
                    "Keep all factual meeting/email details. Do not invent items."
                ),
            },
            {"role": "user", "content": template},
        ],
    }
    try:
        with httpx.Client(timeout=settings.openai_timeout_seconds) as client:
            response = client.post(f"{base}/chat/completions", headers=headers, json=payload)
        if response.status_code >= 400:
            return None
        return response.json()["choices"][0]["message"]["content"]
    except Exception:  # noqa: BLE001
        return None
