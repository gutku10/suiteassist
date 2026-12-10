# API Gateway

Public backend entry point for web, mobile, and Chrome extension clients.

## Responsibilities (Phase 1+)

- Single public HTTP entry
- CORS
- Health check and internal service health aggregation
- (Later) auth/sessions, routing, request ID / user context propagation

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

## Tests

```bash
pytest
```

## Docker

Built and started via the root `docker-compose.yml`. Published on host port `8000`.
