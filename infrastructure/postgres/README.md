# PostgreSQL + pgvector

Local development database for all backend services.

## Image

`pgvector/pgvector:pg16` — PostgreSQL 16 with the `vector` extension.

## Initialization

`init.sql` runs once on first volume creation and:

1. Enables `vector` (pgvector).
2. Creates service-owned schemas: `assistant`, `google`, `memory`, `automation`.

No business tables are created in Phase 1.

## Ownership rule

Services must only create/query tables in their own schema. Cross-service access goes through REST APIs.

## Connect from the host

```bash
psql postgresql://executive:executive_dev_password@localhost:5432/executive_assistant
```

Verify pgvector:

```sql
SELECT extname, extversion FROM pg_extension WHERE extname = 'vector';
```
