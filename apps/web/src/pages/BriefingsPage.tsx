import { useEffect, useState } from "react";
import type { Briefing, BriefingSettings } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { api } from "../lib/api";

export function BriefingsPage() {
  const [briefings, setBriefings] = useState<Briefing[]>([]);
  const [settings, setSettings] = useState<BriefingSettings | null>(null);
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [enabled, setEnabled] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      setError(null);
      const [list, currentSettings] = await Promise.all([
        api.listBriefings(),
        api.getBriefingSettings(),
      ]);
      setBriefings(list);
      setSettings(currentSettings);
      setTimezone(currentSettings.timezone);
      setEnabled(currentSettings.enabled);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to load briefings");
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function saveSettings() {
    setBusy(true);
    try {
      const updated = await api.updateBriefingSettings({ timezone, enabled });
      setSettings(updated);
      setMessage("Briefing settings saved.");
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to save settings");
    } finally {
      setBusy(false);
    }
  }

  async function runNow() {
    setBusy(true);
    setMessage(null);
    try {
      const result = await api.runBriefing(true);
      setMessage(`Briefing run: ${String(result.status)}`);
      await load();
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Briefing run failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="space-y-6">
      <div className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-6 shadow-panel backdrop-blur md:p-8">
        <h1 className="font-display text-3xl font-semibold text-ink-950">Briefings</h1>
        <p className="mt-1 text-sm text-ink-700">
          Morning digests at 9:00 in your timezone. Manual runs are available for demos.
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-[1fr_auto_auto] md:items-end">
          <label className="block text-sm">
            <span className="mb-2 block font-medium text-ink-800">Timezone</span>
            <input
              value={timezone}
              onChange={(event) => setTimezone(event.target.value)}
              className="w-full rounded-2xl border border-ink-900/10 bg-white/80 px-4 py-3 outline-none ring-moss-500 focus:ring-2"
            />
          </label>
          <label className="flex items-center gap-2 rounded-2xl border border-ink-900/10 bg-white/70 px-4 py-3 text-sm">
            <input
              type="checkbox"
              checked={enabled}
              onChange={(event) => setEnabled(event.target.checked)}
            />
            Enabled
          </label>
          <div className="flex gap-2">
            <button
              type="button"
              disabled={busy}
              onClick={() => void saveSettings()}
              className="rounded-2xl border border-ink-900/15 px-4 py-3 text-sm font-medium"
            >
              Save
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={() => void runNow()}
              className="rounded-2xl bg-moss-600 px-4 py-3 text-sm font-semibold text-mist-50"
            >
              Run now
            </button>
          </div>
        </div>

        {settings && (
          <p className="mt-3 text-xs text-ink-700">
            Current: {settings.timezone} · {settings.enabled ? "enabled" : "disabled"}
          </p>
        )}
        {message && <p className="mt-3 text-sm text-moss-700">{message}</p>}
        {error && <p className="mt-3 text-sm text-copper-600">{error}</p>}
      </div>

      <div className="space-y-4">
        {briefings.length === 0 && (
          <div className="rounded-[28px] border border-dashed border-ink-900/15 bg-white/50 px-5 py-8 text-sm text-ink-700">
            No briefings stored yet.
          </div>
        )}
        {briefings.map((briefing) => (
          <article
            key={briefing.id}
            className="rounded-[28px] border border-ink-900/10 bg-mist-50/85 p-6 shadow-panel"
          >
            <h2 className="font-semibold text-ink-900">{briefing.subject}</h2>
            <p className="mt-1 text-xs text-ink-700">
              {briefing.run_date} · {new Date(briefing.created_at).toLocaleString()}
            </p>
            <pre className="mt-4 whitespace-pre-wrap rounded-2xl bg-white/70 p-4 text-sm leading-relaxed text-ink-800">
              {briefing.body}
            </pre>
          </article>
        ))}
      </div>
    </section>
  );
}
