# Phase 6 — Web Application

## Implemented

- Vite + React + TypeScript + Tailwind app in `apps/web`
- Shared `@suiteassist/types` and `@suiteassist/api-client`
- Screens: Chat, Approvals, Briefings, Settings
- Google OAuth return route at `/google/connected`
- Immersive first-run onboarding at `/welcome` (identity → Google → enter app)
- Onboarding gate: dashboard routes redirect until `suiteassist.onboarded` is set
- Brand-led app shell with atmospheric background

## Run

```bash
cd apps/web
npm install
npm run dev
```

Requires the Docker backend stack on port 8000.
