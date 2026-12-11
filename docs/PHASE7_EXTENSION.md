# Phase 7 — Chrome Extension

## Implemented

- Manifest V3 extension in `apps/extension`
- Side panel UI (Chat, Approvals, Briefings, Settings)
- Immersive first-run onboarding before the main panel
- Shared API client against the gateway (`X-User-Id`)
- `chrome.storage.local` for user ID, API base URL, and onboarding flag
- Toolbar action opens the side panel
- Host permissions for `localhost:8000` / `127.0.0.1:8000`

## Load unpacked

```bash
cd apps/extension
npm install
npm run build
```

Then Chrome → `chrome://extensions` → Developer mode → Load unpacked → `apps/extension/dist`.

## Limitations

- Google OAuth redirect is configured for the web app; extension opens consent in a tab, then you return to the side panel and tap Check connection.
- Changing API host away from localhost requires updating `host_permissions` in the manifest and rebuilding.
- Provisional identity only (`X-User-Id`); no real gateway sessions yet.
