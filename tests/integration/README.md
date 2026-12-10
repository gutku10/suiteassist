# Integration Tests

Cross-service tests that exercise the running stack (gateway + internal services + Postgres).

## Phase status

**Phase 1:** placeholder. Add concrete tests once services expose business endpoints (Phase 9 focus, with earlier smoke tests as useful).

## Planned smoke checks

- Gateway `/health` and `/api/v1/health/services`
- Postgres connectivity and pgvector extension
- (Later) OAuth, chat, memory, briefing flows
