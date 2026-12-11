import { useCallback, useEffect, useState } from "react";
import {
  Pressable,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  View,
} from "react-native";
import Markdown from "react-native-markdown-display";
import type { Briefing, BriefingSettings } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { Panel } from "../components/Panel";
import type { MobileApi } from "../lib/api";
import { colors } from "../lib/theme";

type BriefingsScreenProps = {
  api: MobileApi;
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

export function BriefingsScreen({ api }: BriefingsScreenProps) {
  const [items, setItems] = useState<Briefing[]>([]);
  const [settings, setSettings] = useState<BriefingSettings | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [enabled, setEnabled] = useState(true);
  const [sendTime, setSendTime] = useState("09:00");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async () => {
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
  }, [api]);

  useEffect(() => {
    void load();
    const timer = setInterval(() => void load(), 20_000);
    return () => clearInterval(timer);
  }, [load]);

  async function onRefresh() {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }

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
    <Panel
      title="Briefings"
      subtitle="Emailed morning digests stay here. Default send time is 9:00 AM."
    >
      <ScrollView
        contentContainerStyle={styles.content}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => void onRefresh()} />}
      >
        <Text style={styles.label}>Timezone</Text>
        <TextInput
          value={timezone}
          onChangeText={setTimezone}
          autoCapitalize="none"
          style={styles.input}
        />

        <Text style={styles.label}>Send time (HH:MM, 24h)</Text>
        <TextInput
          value={sendTime}
          onChangeText={setSendTime}
          autoCapitalize="none"
          placeholder="09:00"
          style={styles.input}
        />

        <View style={styles.switchRow}>
          <Text style={styles.switchLabel}>Enabled</Text>
          <Switch value={enabled} onValueChange={setEnabled} />
        </View>

        <View style={styles.actions}>
          <Pressable disabled={busy} onPress={() => void saveSettings()} style={styles.secondary}>
            <Text style={styles.secondaryText}>Save</Text>
          </Pressable>
          <Pressable disabled={busy} onPress={() => void runNow()} style={styles.run}>
            <Text style={styles.runText}>Run now</Text>
          </Pressable>
        </View>

        {settings ? (
          <Text style={styles.meta}>
            {formatClock(settings.send_hour ?? 9, settings.send_minute ?? 0)} {settings.timezone} ·{" "}
            {settings.enabled ? "enabled" : "disabled"}
          </Text>
        ) : null}
        {message ? <Text style={styles.message}>{message}</Text> : null}
        {error ? <Text style={styles.error}>{error}</Text> : null}

        {items.length === 0 ? (
          <View style={styles.empty}>
            <Text style={styles.emptyText}>No briefings stored yet.</Text>
          </View>
        ) : (
          <View style={styles.list}>
            {items.map((item) => {
              const active = selected?.id === item.id;
              return (
                <Pressable
                  key={item.id}
                  onPress={() => setSelectedId(item.id)}
                  style={[styles.row, active && styles.rowActive]}
                >
                  <Text style={[styles.rowTitle, active && styles.rowTitleActive]}>
                    {item.subject}
                  </Text>
                  <Text style={[styles.rowMeta, active && styles.rowMetaActive]}>
                    {item.run_date}
                    {item.email_message_id ? " · emailed" : ""}
                  </Text>
                </Pressable>
              );
            })}
          </View>
        )}

        {selected ? (
          <View style={styles.card}>
            <Text style={styles.cardTitle}>{selected.subject}</Text>
            <Text style={styles.cardMeta}>
              {selected.run_date} · {new Date(selected.created_at).toLocaleString()}
              {selected.email_message_id ? ` · Gmail id ${selected.email_message_id}` : ""}
            </Text>
            <Markdown style={markdownStyles}>{selected.body}</Markdown>
          </View>
        ) : null}
      </ScrollView>
    </Panel>
  );
}

const styles = StyleSheet.create({
  content: { gap: 10, paddingBottom: 24 },
  label: { fontSize: 12, fontWeight: "600", color: colors.ink800 },
  input: {
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    borderRadius: 14,
    backgroundColor: "rgba(255,255,255,0.85)",
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
    color: colors.ink900,
  },
  switchRow: {
    marginTop: 4,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  switchLabel: { fontSize: 14, color: colors.ink800, fontWeight: "600" },
  actions: { flexDirection: "row", gap: 8 },
  secondary: {
    flex: 1,
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.15)",
    borderRadius: 14,
    paddingVertical: 12,
    alignItems: "center",
  },
  secondaryText: { color: colors.ink800, fontWeight: "600", fontSize: 14 },
  run: {
    flex: 1,
    backgroundColor: colors.moss600,
    borderRadius: 14,
    paddingVertical: 12,
    alignItems: "center",
  },
  runText: { color: colors.mist50, fontWeight: "700", fontSize: 14 },
  meta: { fontSize: 12, color: colors.ink700 },
  message: { color: colors.moss700, fontSize: 12 },
  error: { color: colors.copper600, fontSize: 12 },
  empty: {
    borderWidth: 1,
    borderStyle: "dashed",
    borderColor: "rgba(18, 22, 15, 0.15)",
    borderRadius: 16,
    padding: 16,
  },
  emptyText: { color: colors.ink700, fontSize: 13 },
  list: { gap: 8 },
  row: {
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    backgroundColor: "rgba(255,255,255,0.75)",
    borderRadius: 14,
    padding: 12,
  },
  rowActive: {
    backgroundColor: colors.ink900,
    borderColor: colors.ink900,
  },
  rowTitle: { fontSize: 13, fontWeight: "700", color: colors.ink900 },
  rowTitleActive: { color: colors.mist50 },
  rowMeta: { marginTop: 4, fontSize: 11, color: colors.ink700 },
  rowMetaActive: { color: "rgba(244,241,232,0.8)" },
  card: {
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    backgroundColor: "rgba(255,255,255,0.8)",
    borderRadius: 16,
    padding: 14,
  },
  cardTitle: { fontSize: 15, fontWeight: "700", color: colors.ink950 },
  cardMeta: { marginTop: 4, fontSize: 11, color: colors.ink700, marginBottom: 8 },
});

const markdownStyles = StyleSheet.create({
  body: { color: colors.ink800, fontSize: 13, lineHeight: 20 },
  strong: { fontWeight: "700", color: colors.ink950 },
  heading3: { fontSize: 14, fontWeight: "700", marginTop: 6, marginBottom: 4 },
  paragraph: { marginTop: 0, marginBottom: 6 },
});
