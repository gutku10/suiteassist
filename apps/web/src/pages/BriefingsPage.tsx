import { useEffect, useState } from "react";
import type { Briefing, BriefingSettings } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { MarkdownMessage } from "../components/MarkdownMessage";
import { api } from "../lib/api";

function formatClock(hour: number, minute: number): string {
  return `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}`;
}

function parseClock(value: string): { send_hour: number; send_minute: number } {
  const [hourText, minuteText] = value.split(":");
  return {
    send_hour: Number(hourText || "9"),
    send_minute: Number(minuteText || "0"),
  };
}

export function BriefingsPage() {
  const [briefings, setBriefings] = useState<Briefing[]>([]);
  const [settings, setSettings] = useState<BriefingSettings | null>(null);
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [enabled, setEnabled] = useState(true);
  const [sendTime, setSendTime] = useState("09:00");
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
      setSendTime(
        formatClock(currentSettings.send_hour ?? 9, currentSettings.send_minute ?? 0),
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to load briefings");
    }
  }

  useEffect(() => {
    void load();
    const timer = window.setInterval(() => void load(), 20_000);
    return () => window.clearInterval(timer);
  }, []);

  async function saveSettings() {
    setBusy(true);
    setError(null);
    try {
      const clock = parseClock(sendTime);
      const updated = await api.updateBriefingSettings({
        timezone,
        enabled,
        send_hour: clock.send_hour,
        send_minute: clock.send_minute,
      });
      setSettings(updated);
      const clockLabel = `${formatClock(updated.send_hour, updated.send_minute)} ${updated.timezone}`;
      const now = new Date();
      const localMinutes = now.getHours() * 60 + now.getMinutes();
      const sendMinutes = updated.send_hour * 60 + updated.send_minute;
      const when =
        !updated.enabled
          ? "Schedule disabled."
          : localMinutes <= sendMinutes
            ? `Armed for today at ${clockLabel}.`
            : `Next automatic send tomorrow at ${clockLabel}.`;
      setMessage(`Briefing settings saved. ${when}`);
      await load();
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
          Daily digests in your timezone. Default send time is 9:00 AM; change it below.
        </p>

        <div className="mt-6 grid gap-4 md:grid-cols-2 lg:grid-cols-4 md:items-end">
          <label className="block text-sm">
            <span className="mb-2 block font-medium text-ink-800">Timezone</span>
            <input
              value={timezone}
              onChange={(event) => setTimezone(event.target.value)}
              className="w-full rounded-2xl border border-ink-900/10 bg-white/80 px-4 py-3 outline-none ring-moss-500 focus:ring-2"
            />
          </label>
          <label className="block text-sm">
            <span className="mb-2 block font-medium text-ink-800">Send time</span>
            <input
              type="time"
              value={sendTime}
              onChange={(event) => setSendTime(event.target.value)}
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
            Current: {formatClock(settings.send_hour ?? 9, settings.send_minute ?? 0)}{" "}
            {settings.timezone} · {settings.enabled ? "enabled" : "disabled"}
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
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="font-semibold text-ink-900">{briefing.subject}</h2>
                <p className="mt-1 text-xs text-ink-700">
                  {briefing.run_date} · {new Date(briefing.created_at).toLocaleString()}
                  {briefing.email_message_id
                    ? ` · Gmail id ${briefing.email_message_id}`
                    : ""}
                </p>
              </div>
              {briefing.email_message_id ? (
                <span className="rounded-full bg-moss-600/15 px-3 py-1 text-xs font-medium text-moss-700">
                  Emailed
                </span>
              ) : null}
            </div>
            <div className="mt-4 rounded-2xl bg-white/70 p-4 text-sm leading-relaxed text-ink-800">
              <MarkdownMessage content={briefing.body} />
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
