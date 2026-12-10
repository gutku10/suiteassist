# Tech Stack

## Backend

| Technology | Use |
|------------|-----|
| Python 3.12 | Runtime (Docker images; local may use 3.11+ if 3.12 unavailable) |
| FastAPI | HTTP APIs for all services |
| Pydantic / pydantic-settings | Schemas and environment config |
| SQLAlchemy + Alembic | ORM and migrations (from Phase 2+) |
| HTTPX | Service-to-service HTTP |
| LangGraph | Agent orchestration (Phase 3) |
| OpenAI API | Initial LLM provider (Phase 3) |
| Google API client libraries | Gmail + Calendar (Phase 2) |
| APScheduler | Daily briefing jobs (Phase 5) |
| Pytest | Unit/integration tests |

## Database

| Technology | Use |
|------------|-----|
| PostgreSQL | Primary store |
| pgvector | Semantic memory retrieval |

One instance for local development; logical schemas per service.

## Frontend (later phases)

| App | Stack |
|-----|-------|
| Web | React, TypeScript, Vite, Tailwind CSS |
| Mobile | React Native, Expo, TypeScript |
| Extension | Manifest V3, React, TypeScript, Vite |

## Shared packages (planned)

- `packages/types` — shared TypeScript types aligned with API contracts
- `packages/api-client` — thin REST client used by all three apps

## Infrastructure

| Technology | Use |
|------------|-----|
| Docker | Per-service images |
| Docker Compose | Local multi-service runtime |
| Git | Monorepo version control |

## Explicitly not in initial stack

Kafka, RabbitMQ, Redis, Celery, Kubernetes, service meshes, separate vector DBs, knowledge-graph DBs, WebSockets (SSE only if streaming clearly helps later).

## Configuration

All ports, URLs, and secrets come from environment variables (see `.env.example`). Never hardcode credentials in source.
