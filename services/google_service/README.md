# Google Service

Owns Google OAuth, encrypted credential storage, Gmail, and Calendar integrations.

Google tokens never leave this service. Clients and the LLM only talk to the API Gateway.

## Phase 2 capabilities

- OAuth 2.0 connect / status / disconnect
- Encrypted access + refresh token storage (Fernet)
- Automatic access-token refresh
- Gmail search, get message/thread, drafts, send, labels, trash
- Calendar list/get/create/update/delete + free/busy

Identity for this phase is provisional: callers pass `X-User-Id`.

## Configuration

Set in `.env` / Compose:

- `GOOGLE_OAUTH_CLIENT_ID`
- `GOOGLE_OAUTH_CLIENT_SECRET`
- `GOOGLE_OAUTH_REDIRECT_URI` (default gateway callback)
- `CREDENTIALS_ENCRYPTION_KEY` (Fernet key)

Google Cloud Console authorized redirect URI must match:

`http://localhost:8000/api/v1/google/oauth/callback`

Enable Gmail API and Google Calendar API for the project.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

## Key endpoints

- `GET /api/v1/oauth/authorize`
- `GET /api/v1/oauth/callback`
- `GET /api/v1/oauth/status`
- `DELETE /api/v1/oauth/disconnect`
- `GET/POST/... /api/v1/gmail/...`
- `GET/POST/... /api/v1/calendar/...`

## Tests

```bash
pytest
```

## Migrations

```bash
alembic upgrade head
```

On startup the service also ensures the `google` schema/tables exist for local prototype convenience.
