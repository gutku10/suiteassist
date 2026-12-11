import { useEffect, useState } from "react";
import {
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import type { GoogleStatus } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { Panel } from "../components/Panel";
import type { MobileApi } from "../lib/api";
import {
  getApiBaseUrl,
  getUserId,
  setApiBaseUrl,
  setUserId,
} from "../lib/session";
import { colors } from "../lib/theme";

type SettingsScreenProps = {
  api: MobileApi;
  onSessionChanged: () => void;
};

export function SettingsScreen({ api, onSessionChanged }: SettingsScreenProps) {
  const [userId, setUserIdState] = useState(getUserId());
  const [apiBaseUrl, setApiBaseUrlState] = useState(getApiBaseUrl());
  const [status, setStatus] = useState<GoogleStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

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

  async function onSave() {
    await setUserId(userId);
    await setApiBaseUrl(apiBaseUrl);
    setMessage("Saved. Reconnecting to gateway…");
    setError(null);
    onSessionChanged();
  }

  return (
    <Panel
      title="Settings"
      subtitle="Set the LAN gateway URL for a physical device. Match demo-user with web/extension."
    >
      <ScrollView contentContainerStyle={styles.content}>
        <Text style={styles.label}>User ID</Text>
        <TextInput
          value={userId}
          onChangeText={setUserIdState}
          autoCapitalize="none"
          autoCorrect={false}
          style={styles.input}
          placeholder="demo-user"
          placeholderTextColor={colors.ink700}
        />

        <Text style={styles.label}>API base URL</Text>
        <TextInput
          value={apiBaseUrl}
          onChangeText={setApiBaseUrlState}
          autoCapitalize="none"
          autoCorrect={false}
          style={styles.input}
          placeholder="http://192.168.x.x:8000"
          placeholderTextColor={colors.ink700}
        />

        <Pressable onPress={() => void onSave()} style={styles.save}>
          <Text style={styles.saveText}>Save</Text>
        </Pressable>

        <View style={styles.card}>
          <Text style={styles.cardTitle}>Google</Text>
          <Text style={styles.cardBody}>
            {status?.connected
              ? `Connected as ${status.google_email || "unknown"}`
              : "Not connected — use the web app Settings to start OAuth."}
          </Text>
        </View>

        {message ? <Text style={styles.message}>{message}</Text> : null}
        {error ? <Text style={styles.error}>{error}</Text> : null}
      </ScrollView>
    </Panel>
  );
}

const styles = StyleSheet.create({
  content: { gap: 8, paddingBottom: 24 },
  label: {
    marginTop: 8,
    fontSize: 12,
    fontWeight: "600",
    color: colors.ink800,
  },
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
  save: {
    marginTop: 8,
    backgroundColor: colors.ink900,
    borderRadius: 14,
    paddingVertical: 12,
    alignItems: "center",
  },
  saveText: { color: colors.mist50, fontWeight: "700", fontSize: 14 },
  card: {
    marginTop: 16,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    backgroundColor: "rgba(255,255,255,0.7)",
    padding: 14,
  },
  cardTitle: { fontSize: 16, fontWeight: "700", color: colors.ink950 },
  cardBody: { marginTop: 6, fontSize: 13, color: colors.ink700, lineHeight: 18 },
  message: { marginTop: 10, color: colors.moss700, fontSize: 12 },
  error: { marginTop: 10, color: colors.copper600, fontSize: 12 },
});
