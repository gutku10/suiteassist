# Memory Service

Persistent user memory for SuiteAssist.

## Phase 3 scope

- Unified `memories` table with `memory_type`
- Create / list (keyword filter) / delete APIs
- No embeddings yet (Phase 4)

## Endpoints

- `POST /api/v1/memories`
- `GET /api/v1/memories?query=`
- `DELETE /api/v1/memories/{id}`

Requires `X-User-Id`.

## Tests

```bash
pytest
```
