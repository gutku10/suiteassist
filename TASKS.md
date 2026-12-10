# Tasks

Track phase progress. Update this file at the end of every phase.

## Phase 1 — Project foundation and infrastructure

- [x] Inspect environment and prerequisites
- [x] Create root and docs documentation
- [x] Create Cursor rules (architecture, coding, security, testing, incremental development)
- [x] Scaffold API Gateway (port 8000) with health + service aggregation
- [x] Scaffold Assistant Service (port 8001)
- [x] Scaffold Google Service (port 8002)
- [x] Scaffold Memory Service (port 8003)
- [x] Scaffold Automation Service (port 8004)
- [x] Dockerfiles and requirements for each service
- [x] Docker Compose with PostgreSQL/pgvector and internal network
- [x] Postgres init scripts (extensions + service schemas)
- [x] Client and shared package directory placeholders
- [x] `.gitignore`, `.env.example`
- [x] Health endpoint unit tests
- [x] Full Docker Compose validation (Colima + Compose plugin)
- [x] Local pytest validation (Python 3.11)
- [x] Live health aggregation (local processes + Docker stack)
- [x] PostgreSQL connectivity and pgvector extension verified

**Status:** Complete.

## Phase 2 — Google OAuth and Google API integrations

- [x] OAuth 2.0 flow in Google Service
- [x] Secure credential storage (Fernet-encrypted tokens)
- [x] Token refresh
- [x] Gmail module (CRUD per Gmail semantics)
- [x] Calendar module (CRUD + availability)
- [x] Gateway routes for Google connect/status + API proxy
- [x] Tests for OAuth helpers, Gmail label mapping, Calendar body building, gateway proxy
- [ ] Live Google Cloud OAuth verification (requires user-provided client credentials)

**Status:** Implementation complete pending real Google Cloud credential configuration by the developer.

## Phase 3 — Assistant Service and AI tool execution

- [x] OpenAI provider configuration
- [x] LangGraph single-agent orchestration
- [x] Conversation/message persistence
- [x] Structured tools calling Google + Memory services
- [x] Human-in-the-loop approvals for side effects
- [x] Bounded execution loops
- [x] Tests for agent tools and approvals
- [ ] Live chat validation with a real OPENAI_API_KEY

**Status:** Implementation complete. Set OPENAI_API_KEY to exercise live chat.

## Phase 4 — Persistent memory and semantic retrieval

- [x] Unified memory model with type field
- [x] Embedding generation
- [x] pgvector retrieval
- [x] Extraction from conversations/emails/events
- [x] Duplicate detection and basic conflict resolution
- [x] Tests for create/retrieve/update/delete

**Status:** Complete.

## Phase 5 — Automation and daily briefings

- [x] APScheduler (single instance)
- [x] 9:00 AM briefing in user timezone
- [x] Prioritize meetings/emails using memory
- [x] Send briefing via Gmail
- [x] Persistent job execution records (no duplicates)
- [x] Manual trigger endpoint for demos

**Status:** Complete.

## Phase 6 — Web application

- [x] React + Vite + Tailwind app
- [x] Provisional identity via X-User-Id (gateway sessions deferred)
- [x] Chat UI, approvals, briefings, preferences
- [x] Shared API client usage

**Status:** Complete.

## Phase 7 — Chrome extension

- [ ] Manifest V3 + side panel
- [ ] Same backend identity and sync behavior

## Phase 8 — Mobile application

- [ ] Expo React Native app
- [ ] Configurable backend URL for local network

## Phase 9 — End-to-end integration, security review, testing

- [ ] Cross-client sync checks
- [ ] Security review (tokens, isolation, prompt injection boundaries)
- [ ] Integration tests

## Phase 10 — Documentation and demonstration preparation

- [ ] Demo script
- [ ] Architecture walkthrough notes
- [ ] Known limitations list
