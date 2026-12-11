import { useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  FlatList,
  KeyboardAvoidingView,
  Linking,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import Markdown from "react-native-markdown-display";
import type { Message, PendingApproval } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { Panel } from "../components/Panel";
import type { MobileApi } from "../lib/api";
import { colors } from "../lib/theme";

type ChatBubble = {
  id: string;
  role: "user" | "assistant";
  content: string;
};

type ChatScreenProps = {
  api: MobileApi;
};

export function ChatScreen({ api }: ChatScreenProps) {
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<ChatBubble[]>([]);
  const [draft, setDraft] = useState("");
  const [pending, setPending] = useState<PendingApproval[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const conversations = await api.listConversations();
        if (cancelled || conversations.length === 0) return;
        const latest = conversations[0];
        const history = await api.listMessages(latest.id);
        if (cancelled) return;
        setConversationId(latest.id);
        setMessages(
          history.map((item: Message) => ({
            id: String(item.id),
            role: item.role === "user" ? "user" : "assistant",
            content: item.content,
          })),
        );
      } catch {
        // Fresh session is fine.
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [api]);

  const canSend = useMemo(() => draft.trim().length > 0 && !busy, [draft, busy]);

  async function onSend() {
    if (!canSend) return;
    const content = draft.trim();
    setDraft("");
    setBusy(true);
    setError(null);
    setMessages((current) => [
      ...current,
      { id: `local-${Date.now()}`, role: "user", content },
    ]);

    try {
      const response = await api.chat(content, conversationId);
      setConversationId(response.conversation_id);
      setMessages((current) => [
        ...current,
        {
          id: String(response.message.id),
          role: "assistant",
          content: response.message.content,
        },
      ]);
      setPending(response.pending_approvals || []);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Chat request failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <KeyboardAvoidingView
      style={styles.flex}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
      keyboardVerticalOffset={88}
    >
      <Panel title="Chat" subtitle="Same history as web and extension when user ID matches.">
        <FlatList
          data={messages}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.list}
          ListEmptyComponent={
            <View style={styles.empty}>
              <Text style={styles.emptyText}>
                Ask about meetings, email, or preferences.
              </Text>
            </View>
          }
          renderItem={({ item }) => {
            const isUser = item.role === "user";
            return (
              <View style={[styles.bubble, isUser ? styles.userBubble : styles.assistantBubble]}>
                <Markdown
                  style={isUser ? markdownUserStyles : markdownAssistantStyles}
                  onLinkPress={(url) => {
                    void Linking.openURL(url);
                    return false;
                  }}
                >
                  {item.content}
                </Markdown>
              </View>
            );
          }}
        />

        {busy ? (
          <View style={styles.busyRow}>
            <ActivityIndicator color={colors.moss600} />
            <Text style={styles.busyText}>SuiteAssist is thinking…</Text>
          </View>
        ) : null}

        {pending.length > 0 ? (
          <Text style={styles.pending}>
            {pending.length} pending approval{pending.length === 1 ? "" : "s"} — open Approvals.
          </Text>
        ) : null}

        {error ? <Text style={styles.error}>{error}</Text> : null}

        <TextInput
          value={draft}
          onChangeText={setDraft}
          placeholder="Message SuiteAssist…"
          placeholderTextColor={colors.ink700}
          multiline
          style={styles.input}
        />
        <Pressable
          onPress={() => void onSend()}
          disabled={!canSend}
          style={[styles.send, !canSend && styles.sendDisabled]}
        >
          <Text style={styles.sendText}>Send</Text>
        </Pressable>
      </Panel>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  list: { gap: 10, paddingBottom: 12, flexGrow: 1 },
  empty: {
    borderWidth: 1,
    borderStyle: "dashed",
    borderColor: "rgba(18, 22, 15, 0.15)",
    borderRadius: 16,
    padding: 16,
  },
  emptyText: { color: colors.ink700, fontSize: 13 },
  bubble: {
    maxWidth: "92%",
    borderRadius: 18,
    paddingHorizontal: 12,
    paddingVertical: 10,
  },
  userBubble: {
    alignSelf: "flex-end",
    backgroundColor: colors.ink900,
  },
  assistantBubble: {
    alignSelf: "flex-start",
    backgroundColor: "rgba(255,255,255,0.75)",
  },
  busyRow: { flexDirection: "row", alignItems: "center", gap: 8, marginBottom: 8 },
  busyText: { color: colors.moss600, fontSize: 13 },
  pending: {
    backgroundColor: "rgba(181, 106, 60, 0.12)",
    borderRadius: 12,
    padding: 10,
    marginBottom: 8,
    fontSize: 12,
    color: colors.ink800,
  },
  error: { color: colors.copper600, marginBottom: 8, fontSize: 12 },
  input: {
    minHeight: 72,
    borderWidth: 1,
    borderColor: "rgba(18, 22, 15, 0.1)",
    borderRadius: 16,
    backgroundColor: "rgba(255,255,255,0.85)",
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
    color: colors.ink900,
    textAlignVertical: "top",
  },
  send: {
    marginTop: 10,
    backgroundColor: colors.moss600,
    borderRadius: 16,
    paddingVertical: 12,
    alignItems: "center",
  },
  sendDisabled: { opacity: 0.4 },
  sendText: { color: colors.mist50, fontWeight: "700", fontSize: 14 },
});

const markdownAssistantStyles = StyleSheet.create({
  body: { color: colors.ink900, fontSize: 14, lineHeight: 20 },
  heading3: { color: colors.ink950, fontSize: 15, fontWeight: "700", marginTop: 4, marginBottom: 4 },
  strong: { fontWeight: "700", color: colors.ink950 },
  link: { color: colors.moss700, textDecorationLine: "underline" },
  bullet_list: { marginVertical: 4 },
  ordered_list: { marginVertical: 4 },
  list_item: { marginVertical: 2 },
  paragraph: { marginTop: 0, marginBottom: 6 },
});

const markdownUserStyles = StyleSheet.create({
  body: { color: colors.mist50, fontSize: 14, lineHeight: 20 },
  heading3: { color: colors.mist50, fontSize: 15, fontWeight: "700", marginTop: 4, marginBottom: 4 },
  strong: { fontWeight: "700", color: colors.mist50 },
  link: { color: colors.mist50, textDecorationLine: "underline" },
  bullet_list: { marginVertical: 4 },
  ordered_list: { marginVertical: 4 },
  list_item: { marginVertical: 2 },
  paragraph: { marginTop: 0, marginBottom: 6 },
});
