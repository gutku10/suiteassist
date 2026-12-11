# Integration Tests

Cross-service checks against a running Docker stack (gateway on port 8000).

## Run

```bash
# from repo root, with Compose healthy
pip install -r tests/integration/requirements.txt
pytest tests/integration -q
```

Optional:

```bash
GATEWAY_URL=http://localhost:8000 pytest tests/integration -q
```

Tests skip automatically when the gateway `/health` endpoint is unreachable.

## Coverage (Phase 9)

- Gateway and aggregated service health
- Missing `X-User-Id` → 401 on protected routes
- Google status never returns OAuth tokens
- Memory isolation across users
- Cross-client identity sync via shared `X-User-Id`
