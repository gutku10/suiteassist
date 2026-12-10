# API Gateway

Public backend entry point for web, mobile, and Chrome extension clients.

## Responsibilities (Phase 1–2)

- Single public HTTP entry
- CORS
- Health check and internal service health aggregation
- Proxy Google OAuth/status/API routes to Google Service
- (Later) auth/sessions, request ID / user context propagation

Does **not** contain AI orchestration or Google business logic.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Endpoints

- `GET /health` — gateway process health
- `GET /api/v1/health/services` — aggregate internal service health
- `GET /api/v1/google/oauth/authorize` — start OAuth (`X-User-Id` required)
- `GET /api/v1/google/oauth/callback` — Google redirect target
- `GET /api/v1/google/status` — connection status
- `DELETE /api/v1/google/disconnect` — revoke/delete credentials
- `/api/v1/google/gmail/*` and `/api/v1/google/calendar/*` — proxied APIs

## Tests

```bash
pytest
```

## Docker

Built and started via the root `docker-compose.yml`. Published on host port `8000`.
