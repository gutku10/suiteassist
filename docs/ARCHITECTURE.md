# Architecture

## Why coarse-grained microservices (not a monolith, not fine-grained)

**Not a monolith:** Google credentials, LLM orchestration, memory/embeddings, and scheduling have different failure modes, secrets, and scaling needs. Separating them keeps blast radius small and makes ownership of tables/APIs clear for the assessment.

**Not highly distributed:** We intentionally avoid Kafka, Redis, Celery, Kubernetes, and per-feature microservices. Five services are enough to isolate the hard boundaries (public entry, AI, Google, memory, jobs) while remaining understandable and runnable on a laptop.

**Rule:** one service per clear responsibility; cross-service access only via REST; no shared database tables.

## Service map

```mermaid
flowchart LR
  subgraph clients [Clients]
    Web[Web App]
    Mobile[Mobile App]
    Ext[Chrome Extension]
  end

  Gateway[API Gateway :8000]

  subgraph internal [Internal Docker network]
    Assistant[Assistant Service :8001]
    Google[Google Service :8002]
    Memory[Memory Service :8003]
    Automation[Automation Service :8004]
    PG[(PostgreSQL + pgvector)]
  end

  Web --> Gateway
  Mobile --> Gateway
  Ext --> Gateway

  Gateway --> Assistant
  Gateway --> Google
  Gateway --> Memory
  Gateway --> Automation

  Assistant --> Google
  Assistant --> Memory
  Automation --> Google
  Automation --> Memory
  Automation --> Assistant

  Assistant --> PG
  Google --> PG
  Memory --> PG
  Automation --> PG
```

## Responsibilities

### API Gateway

- Single public entry (`/api/v1/...`).
- Auth/session (planned), CORS, request IDs, user context propagation.
- Route/proxy to internal services.
- Lightweight health aggregation.
- **Must not** contain AI orchestration or Google business logic.

### Assistant Service

- LLM provider integration and LangGraph agent (planned).
- Conversations, tool calling, approvals, execution history.
- Calls Google Service and Memory Service APIs.

### Google Service

- OAuth, credential storage, token refresh.
- Gmail and Calendar modules.
- Only service that holds Google tokens.

### Memory Service

- Unified memory model, embeddings, pgvector retrieval.
- Extraction/update APIs used by Assistant and Automation.

### Automation Service

- APScheduler (single instance for the prototype).
- Daily briefing generation/send/storage.
- Job execution records to prevent duplicates.

## Data ownership

| Schema / ownership | Owner service |
|--------------------|---------------|
| `assistant` | Assistant Service |
| `google` | Google Service |
| `memory` | Memory Service |
| `automation` | Automation Service |

One PostgreSQL instance locally. Services must not query another service’s tables.

## Communication

- REST + JSON over HTTPX.
- Public clients → Gateway only.
- Internal URLs via environment variables.
- Authenticated service-to-service calls (planned; document in security phases).

## Local vs future AWS

**Local:** Docker Compose, one Postgres, gateway published on host port 8000, internal services on a private network.

**Future AWS (not implemented now):** container services (e.g. ECS/Fargate) or App Runner per service, RDS Postgres with pgvector, Secrets Manager for OAuth/API keys, ALB in front of the gateway, CloudWatch logs. Keep the same service boundaries so local mental model maps to production.

## Phase 1 reality

Only health endpoints and wiring exist. No business tables, OAuth, agent graphs, or client apps yet.
