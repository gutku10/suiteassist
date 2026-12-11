# Phase 9 — Hardening

## Implemented

- Server-side validation for approval-gated side effects (email, message/event ids, action allow-list)
- Untrusted email/calendar tool outputs wrapped in `<untrusted_source>` markers
- Stronger agent system prompt against prompt injection and secret leakage
- Gateway auth regression tests for missing `X-User-Id`
- Google status shape tests (no OAuth tokens in responses)
- Live integration suite under `tests/integration/` (health, auth, isolation, cross-client sync)

## Security review notes

| Area | Status |
|------|--------|
| Google tokens never returned by status APIs | Covered by unit + integration checks |
| User isolation via `X-User-Id` on memory/approvals/conversations | Covered by integration tests |
| Side effects require human approval | Existing design; validation tightened |
| Prompt injection from email/calendar content | Prompt + untrusted wrappers; not a hard guarantee |
| Provisional client identity (`X-User-Id`) | Still not real login/sessions |
| Service-to-service auth between internal services | Still open on Docker network (prototype) |

## Run tests

```bash
# Unit (examples)
cd services/assistant_service && pytest -q
cd services/api_gateway && pytest -q
cd services/google_service && pytest -q

# Integration (Compose stack must be up)
pip install -r tests/integration/requirements.txt
pytest tests/integration -q
```

## Remaining

- Real gateway sessions / login
- Authenticated service-to-service calls
- Broader E2E chat→approval→Google execute path with fixtures
