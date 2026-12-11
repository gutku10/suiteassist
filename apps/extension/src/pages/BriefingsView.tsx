import { useEffect, useState } from "react";
import type { Briefing, BriefingSettings } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { MarkdownMessage } from "../components/MarkdownMessage";
import type { ExtensionApi } from "../lib/api";

type BriefingsViewProps = {
  api: ExtensionApi;
};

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

export function BriefingsView({ api }: BriefingsViewProps) {
  const [items, setItems] = useState<Briefing[]>([]);
  const [settings, setSettings] = useState<BriefingSettings | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [enabled, setEnabled] = useState(true);
  const [sendTime, setSendTime] = useState("09:00");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      setError(null);
      const [list, currentSettings] = await Promise.all([
        api.listBriefings(),
        api.getBriefingSettings(),
      ]);
      setItems(list);
      setSettings(currentSettings);
      setTimezone(currentSettings.timezone);
      setEnabled(currentSettings.enabled);
      setSendTime(
        formatClock(currentSettings.send_hour ?? 9, currentSettings.send_minute ?? 0),
      );
      if (list.length > 0) {
        setSelectedId((current) => current ?? list[0].id);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Failed to load briefings");
    }
  }

  useEffect(() => {
    void load();
    const timer = window.setInterval(() => void load(), 20_000);
    return () => window.clearInterval(timer);
  }, [api]);

  async function saveSettings() {
    setBusy(true);
    try {
      const clock = parseClock(sendTime);
      const updated = await api.updateBriefingSettings({
        timezone,
        enabled,
        send_hour: clock.send_hour,
        send_minute: clock.send_minute,
      });
      setSettings(updated);
      setMessage(
        `Saved. Sends at ${formatClock(updated.send_hour, updated.send_minute)} ${updated.timezone}.`,
      );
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

  const selected = items.find((item) => item.id === selectedId) || items[0] || null;

  return (
    <section className="space-y-3">
      <div className="rounded-[22px] border border-ink-900/10 bg-mist-50/85 p-4 shadow-panel">
        <h1 className="font-display text-xl font-semibold text-ink-950">Briefings</h1>
        <p className="mt-1 text-xs text-ink-700">
          History of emailed digests. Default send time is 9:00 AM.
        </p>

        <label className="mt-3 block text-[11px] font-medium">Timezone</label>
        <input
          value={timezone}
          onChange={(event) => setTimezone(event.target.value)}
          className="mt-1 w-full rounded-2xl border border-ink-900/10 bg-white/80 px-3 py-2 text-xs outline-none ring-moss-500 focus:ring-2"
        />

        <label className="mt-3 block text-[11px] font-medium">Send time</label>
        <input
          type="time"
          value={sendTime}
          onChange={(event) => setSendTime(event.target.value)}
          className="mt-1 w-full rounded-2xl border border-ink-900/10 bg-white/80 px-3 py-2 text-xs outline-none ring-moss-500 focus:ring-2"
        />

        <label className="mt-3 flex items-center gap-2 text-xs">
          <input
            type="checkbox"
            checked={enabled}
            onChange={(event) => setEnabled(event.target.checked)}
          />
          Enabled
        </label>

        <div className="mt-3 flex gap-2">
          <button
            type="button"
            disabled={busy}
            onClick={() => void saveSettings()}
            className="flex-1 rounded-2xl border border-ink-900/15 px-3 py-2 text-xs font-medium disabled:opacity-50"
          >
            Save
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={() => void runNow()}
            className="flex-1 rounded-2xl bg-moss-600 px-3 py-2 text-xs font-semibold text-mist-50 disabled:opacity-50"
          >
            Run now
          </button>
        </div>

        {settings && (
          <p className="mt-2 text-[11px] text-ink-700">
            {formatClock(settings.send_hour ?? 9, settings.send_minute ?? 0)} {settings.timezone} ·{" "}
            {settings.enabled ? "enabled" : "disabled"}
          </p>
        )}
        {message && <p className="mt-2 text-xs text-moss-700">{message}</p>}
        {error && <p className="mt-2 text-xs text-copper-600">{error}</p>}
      </div>

      {items.length === 0 ? (
        <div className="rounded-[22px] border border-dashed border-ink-900/15 px-3 py-5 text-xs text-ink-700">
          No briefings stored yet.
        </div>
      ) : (
        <>
          <div className="space-y-2">
            {items.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setSelectedId(item.id)}
                className={[
                  "w-full rounded-2xl border px-3 py-3 text-left transition",
                  selected?.id === item.id
                    ? "border-ink-900 bg-ink-900 text-mist-50"
                    : "border-ink-900/10 bg-white/70 text-ink-900",
                ].join(" ")}
              >
                <div className="text-xs font-semibold">{item.subject}</div>
                <div
                  className={[
                    "mt-1 text-[11px]",
                    selected?.id === item.id ? "text-mist-50/80" : "text-ink-700",
                  ].join(" ")}
                >
                  {item.run_date}
                  {item.email_message_id ? " · emailed" : ""}
                </div>
              </button>
            ))}
          </div>

          {selected && (
            <article className="rounded-[22px] border border-ink-900/10 bg-mist-50/85 p-4 shadow-panel">
              <h2 className="text-sm font-semibold text-ink-900">{selected.subject}</h2>
              <p className="mt-1 text-[11px] text-ink-700">
                {selected.run_date} · {new Date(selected.created_at).toLocaleString()}
                {selected.email_message_id ? ` · Gmail id ${selected.email_message_id}` : ""}
              </p>
              <div className="mt-3 rounded-xl bg-white/70 p-3 text-xs leading-relaxed text-ink-800">
                <MarkdownMessage content={selected.body} />
              </div>
            </article>
          )}
        </>
      )}
    </section>
  );
}
