# Phase 8 — Mobile Application

## Implemented

- Expo SDK 52 React Native + TypeScript app in `apps/mobile`
- Tabs: Chat, Approvals, Settings
- Shared API client against the gateway (`X-User-Id`)
- AsyncStorage for user ID + configurable API base URL
- Local/LAN HTTP allowed (iOS ATS local networking + Android cleartext)

## Run

```bash
cd apps/mobile
npm install
npm start
```

Physical devices must use the host machine LAN IP in Settings (e.g. `http://192.168.x.x:8000`).

## Limitations

- Pinned to Expo SDK 52 for Node 21 compatibility (SDK 58+ requires Node 22.13+).
- Google OAuth redirect is web-oriented; connect Google from the web app.
- Provisional identity only (`X-User-Id`); no real gateway sessions yet.
