# SuiteAssist Chrome Extension

Manifest V3 side panel client for quick chat and approvals. Talks only to the API Gateway.

## Responsibilities

- Side panel Chat, Approvals, and Briefings history (same gateway contracts as the web app)
- Settings for provisional `X-User-Id` and API base URL
- Shared `@suiteassist/api-client` / `@suiteassist/types`

## Prerequisites

- Node.js 20+
- Backend stack running on `http://localhost:8000`

## Build

```bash
cd apps/extension
npm install
npm run build
```

Load unpacked in Chrome:

1. Open `chrome://extensions`
2. Enable **Developer mode**
3. **Load unpacked** → select `apps/extension/dist`
4. Click the SuiteAssist toolbar icon to open the side panel

## Dev notes

- `npm run dev` serves the side panel UI in a browser tab for layout work; full Chrome APIs (`sidePanel`, `storage`) need the packed/unpacked extension build.
- Default identity is `demo-user` — match the web app Settings value for shared history/memory.
- OAuth connect still runs best from the web app Settings page (redirect URI).

## Tests

```bash
npm test
```
