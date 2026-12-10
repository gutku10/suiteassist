# Memory Service

Persistent user memory with embeddings and pgvector semantic retrieval.

## Phase 4

- Embedding generation (`text-embedding-3-small`)
- Semantic search via pgvector cosine distance
- Duplicate/conflict handling on create
- Extract+upsert from free-form text

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8003
```

## Tests

```bash
pytest
```
