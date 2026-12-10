# Assistant Service

LLM + LangGraph orchestration, conversations, tool calling, and approval workflow.

## Phase 3

- Chat endpoint runs a single tool-enabled agent
- Safe Google/Memory tools execute immediately
- Side-effect tools queue human approvals
- Conversation/message/agent_run persistence

## Configuration

- `OPENAI_API_KEY` (required for chat)
- `OPENAI_MODEL` (default `gpt-4o-mini`)
- `GOOGLE_SERVICE_URL`
- `MEMORY_SERVICE_URL`
- `MAX_AGENT_ITERATIONS`

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

## Tests

```bash
pytest
```
