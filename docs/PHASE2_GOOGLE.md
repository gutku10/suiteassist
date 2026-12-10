# Phase 2 — Google OAuth and APIs

## What was implemented

- Google Service OAuth authorize/callback/status/disconnect
- Fernet-encrypted token storage in schema `google`
- Token refresh before Gmail/Calendar calls
- Gmail module (search, get, drafts, send, labels/read/archive, trash)
- Calendar module (CRUD + freebusy)
- API Gateway proxies under `/api/v1/google/...`

## Connect flow

1. Client calls `GET /api/v1/google/oauth/authorize` with header `X-User-Id: <id>`
2. Open returned `authorization_url` in a browser
3. Google redirects to gateway callback
4. Tokens are stored encrypted; browser redirects to success URL

## Security notes (current)

- Tokens are encrypted at rest and never returned by status APIs
- Email/calendar bodies are treated as untrusted input for later agent use
- Human approval before send/delete/modify meetings remains a Phase 3 concern for the assistant; raw Google endpoints exist for service use and testing
- Real gateway auth/sessions are not implemented yet (`X-User-Id` is provisional)

## Required external setup

1. Create a Google Cloud project
2. Enable Gmail API + Google Calendar API
3. Create OAuth 2.0 Web client credentials
4. Add redirect URI `http://localhost:8000/api/v1/google/oauth/callback`
5. Put client id/secret and a Fernet key into `.env`
