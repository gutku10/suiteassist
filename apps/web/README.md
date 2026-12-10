# Web Application

React + TypeScript + Vite + Tailwind CSS client for SuiteAssist.

## Features (Phase 6)

- Chat with the LangGraph assistant
- Approvals for side-effecting actions
- Briefing history + manual run / timezone settings
- Google connect status and OAuth launch
- Memory search
- Shared API client (`@suiteassist/api-client`)

## Run

```bash
cp .env.example .env
npm install
npm run dev
```

Open http://localhost:5173

Backend gateway default: `http://localhost:8000` (`VITE_API_BASE_URL`).

## Notes

Identity is provisional via local `X-User-Id` (`demo-user` by default) until gateway sessions are added.
