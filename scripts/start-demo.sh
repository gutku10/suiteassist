#!/usr/bin/env bash
# One-command evaluator launch: ensure config, boot stack, open the web app.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

WEB_URL="${SUITEASSIST_WEB_URL:-http://localhost:5173}"
GATEWAY_URL="${SUITEASSIST_GATEWAY_URL:-http://localhost:8000}"

need_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

need_cmd docker
if ! docker compose version >/dev/null 2>&1; then
  echo "Docker Compose is required (docker compose)." >&2
  exit 1
fi

if [[ ! -f .env ]]; then
  echo "Creating .env from .env.example…"
  cp .env.example .env
fi

ensure_env_value() {
  local key="$1"
  local value="$2"
  if grep -q "^${key}=$" .env || ! grep -q "^${key}=" .env; then
    if grep -q "^${key}=" .env; then
      # portable in-place replace without relying on GNU sed
      local tmp
      tmp="$(mktemp)"
      awk -v k="$key" -v v="$value" 'BEGIN{FS=OFS="="} $1==k {$0=k"="v} {print}' .env >"$tmp"
      mv "$tmp" .env
    else
      printf '%s=%s\n' "$key" "$value" >>.env
    fi
  fi
}

if ! grep -q '^CREDENTIALS_ENCRYPTION_KEY=.\+' .env; then
  echo "Generating CREDENTIALS_ENCRYPTION_KEY…"
  KEY="$(
    python3 -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())' 2>/dev/null \
      || docker run --rm python:3.12-slim bash -c \
        'pip install -q cryptography >/dev/null && python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"' \
      || openssl rand -base64 32
  )"
  ensure_env_value "CREDENTIALS_ENCRYPTION_KEY" "$KEY"
fi

if ! grep -q '^GOOGLE_OAUTH_CLIENT_ID=.\+' .env; then
  cat >&2 <<'EOF'
WARNING: GOOGLE_OAUTH_CLIENT_ID is empty in .env.
  Add your Google Cloud OAuth Web client id/secret, then re-run.
  Redirect URI must be: http://localhost:8000/api/v1/google/oauth/callback
  If the OAuth app is in Testing mode, add each evaluator Google account
  as a test user (or publish the app) — otherwise unknown users cannot connect.
EOF
fi

if ! grep -q '^OPENAI_API_KEY=.\+' .env && ! grep -q '^OPENAI_BASE_URL=.\+' .env; then
  cat >&2 <<'EOF'
WARNING: No OPENAI_API_KEY / OPENAI_BASE_URL set.
  Chat will not work until you add an OpenAI key, or run with the ollama profile
  and set OPENAI_BASE_URL=http://ollama:11434/v1 OPENAI_API_KEY=ollama.
EOF
fi

echo "Starting SuiteAssist (Docker Compose)…"
docker compose up --build -d

echo "Waiting for API gateway…"
for _ in $(seq 1 90); do
  if curl -fsS "${GATEWAY_URL}/health" >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

if ! curl -fsS "${GATEWAY_URL}/health" >/dev/null 2>&1; then
  echo "Gateway did not become healthy at ${GATEWAY_URL}/health" >&2
  docker compose ps >&2 || true
  exit 1
fi

echo "Waiting for web UI…"
for _ in $(seq 1 60); do
  if curl -fsS "${WEB_URL}/health" >/dev/null 2>&1 || curl -fsS "${WEB_URL}" >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

EXT_DIST="${ROOT}/apps/extension/dist"

echo
echo "SuiteAssist is ready:"
echo "  Web UI:     ${WEB_URL}"
echo "  API:        ${GATEWAY_URL}/health"
echo "  Extension:  ${EXT_DIST}"
echo
echo "Chrome extension (no build needed):"
echo "  1. Open chrome://extensions"
echo "  2. Enable Developer mode"
echo "  3. Load unpacked → select:"
echo "     ${EXT_DIST}"
echo
echo "Any Google account can use the app after Connect Google — each browser"
echo "gets an isolated workspace automatically. If Google blocks sign-in,"
echo "add that account as an OAuth test user in Google Cloud Console."
echo

open_browser() {
  local url="$1"
  if command -v open >/dev/null 2>&1; then
    open "$url"
  elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$url"
  elif command -v wslview >/dev/null 2>&1; then
    wslview "$url"
  else
    echo "Open this URL in your browser: $url"
  fi
}

open_browser "$WEB_URL"
