# Phase 4 — Persistent Memory + Semantic Retrieval

## Implemented

- Unified `memory.memories` model with `memory_type`, source tracking, confidence, metadata
- OpenAI `text-embedding-3-small` embeddings (1536-d)
- pgvector cosine semantic search
- Duplicate detection + light conflict resolution on write
- Extraction endpoint for conversation/email/calendar text
- Assistant tools: semantic `retrieve_memories`, `store_memory`, `extract_memories_from_text`
- Chat turns auto-extract durable memories after a successful reply

## APIs

- `POST /api/v1/memories`
- `GET /api/v1/memories?query=&semantic=true`
- `GET/PATCH/DELETE /api/v1/memories/{id}`
- `POST /api/v1/memories/extract`

Gateway proxies the same paths under `/api/v1/memories`.

## Config

```bash
OPENAI_API_KEY=...
EMBEDDING_MODEL=text-embedding-3-small
```

## Notes

- Source text is treated as untrusted during extraction
- If embeddings fail, memories still store and fall back to keyword search
