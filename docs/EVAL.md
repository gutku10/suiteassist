# Evaluator guide

## One command

Prerequisites: Docker + Docker Compose.

```bash
git clone https://github.com/gutku10/suiteassist.git
cd suiteassist
make one
```

(`make demo` and `./scripts/start-demo.sh` are aliases.)

This builds the stack (API + Postgres + web UI), waits for health, and opens
`http://localhost:5173` in your browser. A working `.env` is included for the assessment.

Stop with `make stop`.

## Chrome extension (prebuilt pack)

**Load unpacked path:** `apps/extension/dist`

1. Open `chrome://extensions`
2. Enable **Developer mode**
3. Click **Load unpacked**
4. Select the folder `apps/extension/dist` (absolute path is printed by `make one`)

No `npm install` / build step is required for evaluators.

To rebuild after source changes: `make extension`.

## Unknown / arbitrary test users

**Yes — the app supports unknown evaluators.**

- Each browser automatically gets a private workspace id (`user-<uuid>`).
- Data (chat, memory, Google tokens, briefings) is isolated per workspace.
- No shared `demo-user` account is required.
- Connect any Google account during onboarding.

### Google OAuth caveat (important)

If your Google Cloud OAuth client is in **Testing** mode, Google only allows
sign-in for accounts listed as test users. For an unknown evaluator:

1. Add their Google email under **APIs & Services → OAuth consent screen → Test users**, or
2. Publish the OAuth app (External / Production) so any Google account can connect.

App-side multi-user isolation already works; Google’s consent screen is the gate.

## Required secrets in `.env`

Included for this evaluation. Key variables:

| Variable | Why |
|----------|-----|
| `GOOGLE_OAUTH_CLIENT_ID` / `GOOGLE_OAUTH_CLIENT_SECRET` | Connect Gmail + Calendar |
| `CREDENTIALS_ENCRYPTION_KEY` | Encrypt Google tokens |
| `OPENAI_API_KEY` | Chat / memory extraction |

OAuth redirect URI must be:

`http://localhost:8000/api/v1/google/oauth/callback`

## Optional: local LLM (no OpenAI key)

```bash
# in .env
OPENAI_BASE_URL=http://ollama:11434/v1
OPENAI_API_KEY=ollama
OPENAI_MODEL=llama3.2

docker compose --profile ollama up -d
docker exec -it ea_ollama ollama pull llama3.2
make one
```

## What to try

1. Begin → Connect Google → Enter SuiteAssist
2. Chat: “What’s on my calendar tomorrow?”
3. Slash commands: `/summary`, `/summary important`, `/gmail`, `/calendar`
4. Schedule a meeting with a guest → Approve → ask them to decline → `/calendar`
5. Settings → Memory search after stating a durable preference in chat
6. Load the Chrome extension from `apps/extension/dist` and chat from the side panel
