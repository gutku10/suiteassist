# AI Executive Assistant

Working prototype of an AI-powered executive assistant that connects to Google Calendar and Gmail. Built as a Teamie.ai technical assessment.

**Status:** Phase 6 complete — web app available (`apps/web`); next is Chrome extension.

## What this is

A memory-driven executive assistant accessible through web, mobile, and Chrome extension clients. All intelligence and Google integrations live in the backend. Clients share one identity, conversation history, memory, preferences, approvals, and daily briefings.

## Architecture (high level)

Five coarse-grained FastAPI services behind a single API gateway, plus PostgreSQL with pgvector:

| Service | Port | Responsibility |
|---------|------|----------------|
| API Gateway | 8000 | Auth/session entry point, routing, CORS, request context |
| Assistant Service | 8001 | LLM/agent orchestration, conversations, tool calling |
| Google Service | 8002 | OAuth, Gmail, Calendar (credentials never leave this service) |
| Memory Service | 8003 | Persistent memory, embeddings, semantic retrieval |
| Automation Service | 8004 | Scheduling, daily briefings |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full diagram and rationale.

## Prerequisites

- Docker and Docker Compose (recommended for full stack; Colima works on macOS if Docker Desktop is absent)
- Python 3.12+ preferred for local runs (3.11 is compatible with Phase 1 service code; images use 3.12)
- Node.js 20+ (later phases for clients)
- Git

## Quick start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

Gateway health:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/health/services
```

PostgreSQL is available on `localhost:5432` for inspection. Internal services are reachable only on the Docker network unless you run them locally (see below).

## Run a single service locally (debugging)

```bash
cd services/api_gateway
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Repeat for other services on ports 8001–8004. Point environment variables at local URLs (see `.env.example`).

## Tests

```bash
# Per-service health tests
cd services/api_gateway && pip install -r requirements.txt && pytest
cd services/assistant_service && pip install -r requirements.txt && pytest
# ... same pattern for google_service, memory_service, automation_service
```

## Documentation

| Doc | Purpose |
|-----|---------|
| [TASKS.md](TASKS.md) | Phase checklist and progress |
| [docs/PRODUCT_REQUIREMENTS.md](docs/PRODUCT_REQUIREMENTS.md) | Product requirements |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Service design and communication |
| [docs/TECH_STACK.md](docs/TECH_STACK.md) | Technology choices |
| [docs/CODING_STANDARDS.md](docs/CODING_STANDARDS.md) | Naming and quality rules |
| [docs/DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md) | Phased delivery plan |

## Implemented vs planned

**Implemented (Phase 1–2):** monorepo layout, five FastAPI services, Docker Compose, PostgreSQL + pgvector schemas, Google OAuth + encrypted credentials, Gmail/Calendar modules, gateway Google proxy, docs, Cursor rules, client/package placeholders.

**Not yet implemented:** LangGraph agent, memory extraction, daily briefings, web/mobile/extension UIs, real gateway auth sessions.

See [docs/PHASE2_GOOGLE.md](docs/PHASE2_GOOGLE.md) for OAuth setup.

## License

Proprietary — assessment prototype.


## Web app

```bash
cd apps/web && npm install && npm run dev
```
