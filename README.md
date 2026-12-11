# SuiteAssist (AI Executive Assistant)

Working prototype of an AI-powered executive assistant that connects to Google Calendar and Gmail. Built as a Teamie.ai technical assessment.

**Status:** Phase 9 complete + evaluator packaging (`make demo`).

## Evaluator quick start (one command)

Prerequisites: [Docker](https://docs.docker.com/get-docker/) with Compose.

```bash
cp .env.example .env
# Edit .env: set GOOGLE_OAUTH_CLIENT_ID, GOOGLE_OAUTH_CLIENT_SECRET, OPENAI_API_KEY
make demo
```

That boots Postgres + all services + the web UI, waits until healthy, and opens
**http://localhost:5173** in your browser.

See [docs/EVAL.md](docs/EVAL.md) for unknown-user notes, OAuth test-user caveats, and a demo script.

### Unknown test users

**Yes.** Each browser gets an isolated workspace automatically — no shared demo account.
Any Google account can connect after onboarding. If Google blocks sign-in while the OAuth
app is in Testing mode, add that account as a test user in Google Cloud Console (or publish
the OAuth app). Details in [docs/EVAL.md](docs/EVAL.md).

## What this is

A memory-driven executive assistant accessible through web, mobile, and Chrome extension clients. All intelligence and Google integrations live in the backend. Clients share one identity, conversation history, memory, preferences, approvals, and daily briefings when configured with the same workspace id.

## Architecture (high level)

Five coarse-grained FastAPI services behind a single API gateway, plus PostgreSQL with pgvector, plus a containerized web UI:

| Service | Port | Responsibility |
|---------|------|----------------|
| Web UI | 5173 | Onboarding + chat + approvals + settings + briefings |
| API Gateway | 8000 | Auth header, routing, CORS, request context |
| Assistant Service | 8001 | LLM/agent orchestration, conversations, tool calling |
| Google Service | 8002 | OAuth, Gmail, Calendar (credentials never leave this service) |
| Memory Service | 8003 | Persistent memory, embeddings, semantic retrieval |
| Automation Service | 8004 | Scheduling, daily briefings |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full diagram and rationale.

## Prerequisites

- Docker and Docker Compose (recommended; Colima works on macOS if Docker Desktop is absent)
- Python 3.12+ preferred for local service debugging
- Node.js 20+ only if you develop clients outside Docker
- Git

## Manual Docker start

```bash
cp .env.example .env
docker compose up --build
```

Gateway health:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/health/services
```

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
# Per-service unit tests (Docker image + mounted source)
docker compose run --rm --no-deps -v "$PWD/services/api_gateway:/app" -w /app api_gateway \
  sh -c "pip install -q pytest httpx && pytest -q"

# Live integration (Compose stack must be healthy)
pip install -r tests/integration/requirements.txt
pytest tests/integration -q
```

## Documentation

| Doc | Purpose |
|-----|---------|
| [docs/EVAL.md](docs/EVAL.md) | One-command demo + unknown-user / OAuth notes |
| [TASKS.md](TASKS.md) | Phase checklist and progress |
| [docs/PRODUCT_REQUIREMENTS.md](docs/PRODUCT_REQUIREMENTS.md) | Product requirements |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Service design and communication |
| [docs/TECH_STACK.md](docs/TECH_STACK.md) | Technology choices |
| [docs/CODING_STANDARDS.md](docs/CODING_STANDARDS.md) | Naming and quality rules |
| [docs/DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md) | Phased delivery plan |

## Implemented vs planned

**Implemented (Phase 1–9):** monorepo, five FastAPI services, Google OAuth/Gmail/Calendar, LangGraph assistant, memory, daily briefings, web/extension/mobile clients, hardening + integration tests, evaluator one-command packaging.

**Not yet implemented:** real gateway auth sessions (prototype uses per-browser workspace ids), authenticated service-to-service calls.

See [docs/PHASE9_HARDENING.md](docs/PHASE9_HARDENING.md) for security notes and test commands.

## Chrome extension / mobile (optional)

```bash
cd apps/extension && npm install && npm run build
# Load unpacked from apps/extension/dist

cd apps/mobile && npm install && npm start
```

## License

Proprietary — assessment prototype.
