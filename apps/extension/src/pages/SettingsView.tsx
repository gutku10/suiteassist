import { FormEvent, useEffect, useState } from "react";
import type { GoogleStatus } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import type { ExtensionApi } from "../lib/api";
import {
  getApiBaseUrl,
  getUserId,
  resetOnboarding,
  setApiBaseUrl,
  setUserId,
} from "../lib/session";

type SettingsViewProps = {
  api: ExtensionApi;
  onSessionChanged: () => void;
  onFreshStart?: () => void;
};

export function SettingsView({ api, onSessionChanged, onFreshStart }: SettingsViewProps) {
  const [userId, setUserIdState] = useState(getUserId());
  const [apiBaseUrl, setApiBaseUrlState] = useState(getApiBaseUrl());
  const [status, setStatus] = useState<GoogleStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [disconnecting, setDisconnecting] = useState(false);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const google = await api.getGoogleStatus();
        if (!cancelled) setStatus(google);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.detail : "Failed to load Google status");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [api]);

  async function onSave(event: FormEvent) {
    event.preventDefault();
    await setUserId(userId);
    await setApiBaseUrl(apiBaseUrl);
    setMessage("Saved. Reconnecting to gateway…");
    onSessionChanged();
  }

  async function disconnectGoogle() {
    setDisconnecting(true);
    setError(null);
    try {
      await api.disconnectGoogle();
      await resetOnboarding();
      onFreshStart?.();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Disconnect failed");
      setDisconnecting(false);
    }
  }

  return (
    <section className="space-y-3">
      <div className="rounded-[22px] border border-ink-900/10 bg-mist-50/85 p-4 shadow-panel">
        <h1 className="font-display text-xl font-semibold text-ink-950">Settings</h1>
        <p className="mt-1 text-xs text-ink-700">
          Match the web app user ID so conversations and memory stay in sync.
        </p>

        <form onSubmit={(event) => void onSave(event)} className="mt-4 space-y-3">
          <label className="block text-xs">
            <span className="mb-1 block font-medium">User ID</span>
            <input
              value={userId}
              onChange={(event) => setUserIdState(event.target.value)}
              className="w-full rounded-2xl border border-ink-900/10 bg-white/80 px-3 py-2 outline-none ring-moss-500 focus:ring-2"
              placeholder="user-…"
            />
          </label>
          <label className="block text-xs">
            <span className="mb-1 block font-medium">API base URL</span>
            <input
              value={apiBaseUrl}
              onChange={(event) => setApiBaseUrlState(event.target.value)}
              className="w-full rounded-2xl border border-ink-900/10 bg-white/80 px-3 py-2 outline-none ring-moss-500 focus:ring-2"
              placeholder="http://localhost:8000"
            />
          </label>
          <button
            type="submit"
            className="w-full rounded-2xl bg-ink-900 px-4 py-2 text-xs font-semibold text-mist-50"
          >
            Save
          </button>
        </form>
      </div>

      <div className="rounded-[22px] border border-ink-900/10 bg-mist-50/85 p-4 shadow-panel">
        <h2 className="font-display text-lg font-semibold">Google</h2>
        <p className="mt-2 text-xs text-ink-700">
          {status?.connected
            ? `Connected as ${status.google_name ? `${status.google_name} · ` : ""}${status.google_email || "unknown"}`
            : "Not connected — use Connect Google in onboarding."}
        </p>
        <button
          type="button"
          disabled={disconnecting || !status?.connected}
          onClick={() => void disconnectGoogle()}
          className="mt-3 w-full rounded-2xl border border-ink-900/15 px-4 py-2 text-xs font-medium disabled:opacity-50"
        >
          {disconnecting ? "Disconnecting…" : "Disconnect & start over"}
        </button>
      </div>

      {message && <p className="text-xs text-moss-700">{message}</p>}
      {error && <p className="text-xs text-copper-600">{error}</p>}
    </section>
  );
}
