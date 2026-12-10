# Coding Standards

## Principles

Prefer simple, readable code a human can debug without an AI assistant. Correctness and simplicity beat clever abstractions.

## Python

- Files/dirs, functions, variables: `snake_case`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Private helpers: leading `_`
- Booleans: `is_`, `has_`, `can_` prefixes
- Type hints on public functions
- Docstrings on public modules/classes/functions explaining purpose, not restating the code
- Keep routes thin; put logic in clearly named modules
- Separate external API clients from business logic

## TypeScript

- Components: `PascalCase`
- Functions/variables: `camelCase`
- Types/interfaces: `PascalCase`
- Hooks: `useSomething`
- Constants: `UPPER_SNAKE_CASE`

## Database

- Tables: plural `snake_case`
- Columns: `snake_case`
- PK: `id`; FKs: `entity_id`
- Timestamps: `created_at`, `updated_at` in UTC

## APIs

- Public API prefix: `/api/v1`
- REST methods and meaningful status codes
- Consistent JSON shapes
- Health: `GET /health` returns service name + status only (check DB only when actually probed)

## Project habits

- No empty speculative modules
- No large unrelated “utils” dumps
- No inheritance/factories/frameworks unless clearly justified
- No silent exception swallowing
- Structured logging; never log secrets or full email bodies
- Environment-based config only
- Do not query another service’s tables

## Comments

Comment *why* when non-obvious. Do not narrate what the next line does.
