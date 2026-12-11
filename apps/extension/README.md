# SuiteAssist Chrome Extension

Manifest V3 side panel client for quick chat and approvals. Talks only to the API Gateway.

## Evaluator: load prebuilt pack (no build)

**Folder:** [`apps/extension/dist`](./dist) (repo root: `apps/extension/dist`)

1. Run the backend/web with `make one` from the repo root
2. Open `chrome://extensions`
3. Enable **Developer mode**
4. **Load unpacked** → select `apps/extension/dist`
5. Click the SuiteAssist toolbar icon to open the side panel

## Rebuild (developers)

```bash
# from repo root
make extension

# or
cd apps/extension
npm install
npm run build
```

## Responsibilities

- Side panel Chat, Approvals, and Briefings history (same gateway contracts as the web app)
- Settings for workspace id and API base URL
- Shared `@suiteassist/api-client` / `@suiteassist/types`

## Dev notes

- `npm run dev` serves the side panel UI in a browser tab for layout work; full Chrome APIs (`sidePanel`, `storage`) need the unpacked extension build.
- OAuth connect still runs best from the web app (redirect URI).
- Paste the same workspace id from the web app Settings if you want shared history.

## Tests

```bash
npm test
```
