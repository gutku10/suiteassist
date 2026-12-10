# Assistant Service

LLM integration, LangGraph agent orchestration, conversations, and tool calling.

## Phase 1 scope

Process health endpoint only. Business logic arrives in later phases.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

## Endpoints

- `GET /health` — service process health

## Tests

```bash
pytest
```

## Docker

Built via the root `docker-compose.yml`. Internal port `8001` (not published to the host by default).
