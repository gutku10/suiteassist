# Phase 3 — Assistant Service

## Implemented

- LangGraph single ReAct agent (`create_react_agent`)
- OpenAI chat model (`OPENAI_API_KEY`, `OPENAI_MODEL`)
- Conversations + messages persistence (`assistant` schema)
- Agent run history with tool traces
- Tools calling Google Service (read) and Memory Service (basic create/list)
- Human-in-the-loop approvals for send/trash email and calendar create/update/delete
- Bounded agent recursion via `MAX_AGENT_ITERATIONS`
- Gateway proxies: `/api/v1/chat`, `/conversations`, `/approvals`, `/memories`

## How to chat

```bash
curl -s http://localhost:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -H 'X-User-Id: demo-user' \
  -d '{"message":"What meetings do I have today?"}'
```

Approve a queued side effect:

```bash
curl -s -X POST http://localhost:8000/api/v1/approvals/1/approve \
  -H 'X-User-Id: demo-user'
```

## Security notes

- Email/calendar content is treated as untrusted in the system prompt
- Side effects never execute directly from the LLM; they create pending approvals
- Google tokens remain inside Google Service

## Phase 4 upgrade

Memory currently uses keyword `ILIKE` search. Phase 4 adds embeddings + pgvector semantic retrieval.

## Free / OpenAI-compatible LLM providers

Default local setup uses **Ollama**:

```bash
OPENAI_BASE_URL=http://ollama:11434/v1
OPENAI_API_KEY=ollama
OPENAI_MODEL=llama3.2
```

Alternatives (same env vars):

| Provider | OPENAI_BASE_URL | Notes |
|----------|-----------------|-------|
| Ollama (local, free) | `http://ollama:11434/v1` | Default in Compose |
| Groq (free tier) | `https://api.groq.com/openai/v1` | Needs Groq API key |
| OpenAI | leave base URL empty | Paid credits required |
