import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { GoogleStatus, MemoryItem } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { api } from "../lib/api";
import { getUserId, resetOnboarding, setUserId } from "../lib/session";

export function SettingsPage() {
  const navigate = useNavigate();
  const [userId, setUserIdState] = useState(getUserId());
  const [status, setStatus] = useState<GoogleStatus | null>(null);
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [query, setQuery] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [disconnecting, setDisconnecting] = useState(false);

  async function refresh(searchQuery = query) {
    try {
      setError(null);
      const [google, memoryPayload] = await Promise.all([
        api.getGoogleStatus(),
        api.listMemories(searchQuery.trim() || undefined),
      ]);
      setStatus(google);
      setMemories(memoryPayload.items || []);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to load settings");
    }
  }

  useEffect(() => {
    void refresh("");
  }, []);

  function onSaveUser(event: FormEvent) {
    event.preventDefault();
    setUserId(userId);
    setMessage(`User ID set to ${getUserId()}. Reloading…`);
    window.setTimeout(() => window.location.reload(), 400);
  }

  async function connectGoogle() {
    try {
      const payload = await api.startGoogleOAuth();
      window.location.href = payload.authorization_url;
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "OAuth start failed");
    }
  }

  async function disconnectGoogle() {
    setDisconnecting(true);
    setError(null);
    try {
      await api.disconnectGoogle();
      resetOnboarding();
      navigate("/welcome", { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Disconnect failed");
      setDisconnecting(false);
    }
  }

  return (
    <section className="space-y-6">
      <div className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-6 shadow-panel backdrop-blur md:p-8">
        <h1 className="font-display text-3xl font-semibold text-ink-950">Settings</h1>
        <p className="mt-1 text-sm text-ink-700">
          Each browser gets a private workspace automatically. Paste the same id into the extension
          only if you want shared chat/memory.
        </p>

        <form onSubmit={onSaveUser} className="mt-6 flex flex-col gap-3 md:flex-row">
          <input
            value={userId}
            onChange={(event) => setUserIdState(event.target.value)}
            className="flex-1 rounded-2xl border border-ink-900/10 bg-white/80 px-4 py-3 text-sm outline-none ring-moss-500 focus:ring-2"
            placeholder="user-…"
          />
          <button
            type="submit"
            className="rounded-2xl bg-ink-900 px-5 py-3 text-sm font-semibold text-mist-50"
          >
            Save workspace id
          </button>
        </form>
      </div>

      <div className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-6 shadow-panel md:p-8">
        <h2 className="font-display text-2xl font-semibold">Google</h2>
        <p className="mt-2 text-sm text-ink-700">
          {status?.connected
            ? `Connected as ${status.google_name ? `${status.google_name} · ` : ""}${status.google_email || "unknown"}`
            : "Not connected"}
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => void connectGoogle()}
            className="rounded-2xl bg-moss-600 px-4 py-3 text-sm font-semibold text-mist-50"
          >
            Connect Google
          </button>
          <button
            type="button"
            disabled={disconnecting}
            onClick={() => void disconnectGoogle()}
            className="rounded-2xl border border-ink-900/15 px-4 py-3 text-sm font-medium disabled:opacity-50"
          >
            {disconnecting ? "Disconnecting…" : "Disconnect"}
          </button>
          <button
            type="button"
            onClick={() => void refresh()}
            className="rounded-2xl border border-ink-900/15 px-4 py-3 text-sm font-medium"
          >
            Refresh
          </button>
        </div>
      </div>

      <div className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-6 shadow-panel md:p-8">
        <div className="flex flex-col gap-3 md:flex-row md:items-end">
          <label className="block flex-1 text-sm">
            <span className="mb-2 block font-medium">Memory search</span>
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search stored preferences and facts"
              className="w-full rounded-2xl border border-ink-900/10 bg-white/80 px-4 py-3 outline-none ring-moss-500 focus:ring-2"
            />
          </label>
          <button
            type="button"
            onClick={() => void refresh()}
            className="rounded-2xl bg-moss-600 px-4 py-3 text-sm font-semibold text-mist-50"
          >
            Search
          </button>
        </div>
        <p className="mt-2 text-xs text-ink-700">
          Only durable preferences and facts are saved — casual scheduling chatter usually is not.
        </p>
        <div className="mt-4 space-y-3">
          {memories.length === 0 && (
            <p className="text-sm text-ink-700">No memories found for this query.</p>
          )}
          {memories.map((memory) => (
            <div key={memory.id} className="rounded-2xl bg-white/70 px-4 py-3 text-sm">
              <div className="text-xs uppercase tracking-wide text-ink-700">
                {memory.memory_type}
              </div>
              <div className="mt-1 text-ink-900">{memory.content}</div>
            </div>
          ))}
        </div>
      </div>

      {message && <p className="text-sm text-moss-700">{message}</p>}
      {error && <p className="text-sm text-copper-600">{error}</p>}
    </section>
  );
}
