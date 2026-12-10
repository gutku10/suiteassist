# Phase 5 — Automation & Daily Briefings

## Implemented

- APScheduler single instance inside Automation Service
- Daily job at 09:00 in each user's configured timezone (default `Asia/Kolkata`)
- Pulls today's calendar events + important/unread email + memories
- Prioritizes items using memory keywords/labels
- Generates briefing (LLM polish when OpenAI is configured; template fallback)
- Sends briefing through Gmail via Google Service
- Stores briefing + job execution records
- Duplicate prevention per user/day (`force=true` for manual re-runs)
- Manual trigger for demos

## APIs

- `GET/PUT /api/v1/briefing-settings`
- `POST /api/v1/briefings/run` body: `{"force": true}`
- `GET /api/v1/briefings`
- `GET /api/v1/briefings/{id}`
- `GET /api/v1/job-executions`

All require `X-User-Id`. Gateway proxies the same paths.

## Manual demo

```bash
curl -s -X POST http://localhost:8000/api/v1/briefings/run \
  -H 'Content-Type: application/json' \
  -H 'X-User-Id: demo-user' \
  -d '{"force": true}'
```

## Config

```bash
DEFAULT_BRIEFING_USER_IDS=demo-user
DEFAULT_TIMEZONE=Asia/Kolkata
BRIEFING_HOUR=9
BRIEFING_MINUTE=0
SCHEDULER_ENABLED=true
```
