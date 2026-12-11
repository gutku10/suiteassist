# SuiteAssist Mobile

Expo (React Native + TypeScript) client for Android and iOS. Talks only to the API Gateway.

## Responsibilities

- Chat and Approvals with the same backend identity as web/extension
- Configurable API base URL for LAN devices
- Shared `@suiteassist/api-client` / `@suiteassist/types`

## Prerequisites

- Node.js 18–21 OK (Expo SDK 52; newer Expo needs Node 22+)
- Backend stack on port 8000
- Expo Go on a simulator/device, or `npx expo start`

## Run

```bash
cd apps/mobile
npm install
cp .env.example .env   # optional
npm start
```

Then press `i` / `a` for simulator, or scan the QR code with Expo Go.

On a **physical device**, set API base URL in Settings to your machine’s LAN IP, e.g. `http://192.168.1.10:8000` (not `localhost`).

Default identity is `demo-user` — match web/extension for shared history.

## Tests

```bash
npm test
npm run typecheck
```

## Notes

- Google OAuth connect is handled in the web app (redirect URI).
- Cleartext HTTP to local gateways is enabled for prototype LAN use.
