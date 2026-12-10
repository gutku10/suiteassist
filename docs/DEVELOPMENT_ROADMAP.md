# Development Roadmap

Develop one phase at a time. Do not start the next phase without explicit approval.

## Process for every phase

1. Explain the implementation plan.
2. List files to create/modify.
3. Implement only that phase.
4. Add relevant tests.
5. Run tests and report real results.
6. Update docs and `TASKS.md`.
7. Report limitations and remaining work.
8. Stop.

## Phases

| Phase | Focus | Outcome |
|-------|--------|---------|
| 1 | Foundation | Monorepo, five services, Compose, Postgres/pgvector, docs, rules |
| 2 | Google | OAuth, credential storage, Gmail + Calendar APIs |
| 3 | Assistant | LangGraph agent, tools, conversations, approvals |
| 4 | Memory | Unified memory, embeddings, semantic retrieval |
| 5 | Automation | Scheduler, 9 AM briefing, execution records |
| 6 | Web | React client on shared API |
| 7 | Extension | Chrome MV3 side panel client |
| 8 | Mobile | Expo app + configurable backend URL |
| 9 | Hardening | E2E, security review, integration tests |
| 10 | Demo | Docs, walkthrough, known limitations |

## Current phase

**Phase 1 — complete (code foundation).** Validate Docker Compose on any machine where the Docker daemon and Compose plugin are available.

## Next recommended phase

**Phase 2 — Google OAuth and Google API integrations.**
