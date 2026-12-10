# Product Requirements

## Problem

Executives spend significant time triaging email and calendar noise. They need a single assistant that can act on Gmail and Calendar, remember preferences and commitments, and proactively surface what matters each morning.

## Goals

1. Chatbot executive assistant connected to Google Calendar and Gmail.
2. CRUD on Calendar and Gmail (within real Gmail API semantics — no rewriting sent/received message bodies).
3. Personalized daily briefing emailed at 9:00 AM in the user’s timezone.
4. Persistent memory updated from interactions, emails, and calendar context.
5. Working local prototype.
6. Architecture simple enough for a developer to explain end-to-end without AI assistance.

## Clients (shared backend)

| Client | Role |
|--------|------|
| Web | Primary interactive experience |
| Mobile (Android/iOS) | Same identity and data over a configurable backend URL |
| Chrome extension | Quick access (side panel where appropriate) |

Clients must not implement AI orchestration or Google API calls. The backend is the source of truth for conversations, memory, preferences, approvals, and briefings.

## Functional requirements

### Interactive assistant

- Accept natural-language requests.
- Use tools to read/write Gmail and Calendar via the Google Service.
- Retrieve and update memories via the Memory Service.
- Require human confirmation before sending email, deleting data, or modifying meetings.

### Autonomous operations

- Daily briefing job at 9:00 AM user-local time.
- Aggregate important meetings and emails.
- Use preferences/memories for prioritization.
- Send briefing through Gmail and store a copy.
- Prevent duplicate briefings via persistent execution records.

### Memory

Unified memory records with a type/category field, for example:

- Facts, preferences, relationships, decisions, commitments, past interactions.

Semantic retrieval via embeddings in PostgreSQL (pgvector).

## Non-functional requirements

Priority order: correctness → simplicity → readability → maintainability → reliability → security → scalability → performance as needed.

- Environment-based configuration.
- User-level data isolation.
- Google credentials never exposed to clients or the LLM.
- Treat email/calendar/LLM content as untrusted.
- No arbitrary shell/SQL/HTTP from the LLM.
- Timeouts and bounded agent loops.

## Out of scope for Phase 1

Google OAuth, AI agent, memory extraction, CRUD APIs, briefing logic, and full client UIs. Phase 1 delivers runnable service shells, infrastructure, and documentation only.

## Success criteria (overall assessment)

A reviewer can clone the repo, start the stack locally, connect Google accounts, chat with the assistant, see memory persist, receive or manually trigger a morning briefing, and understand how each service participates.
