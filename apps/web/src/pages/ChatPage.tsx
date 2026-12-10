import { FormEvent, useEffect, useMemo, useState } from "react";
import type { Message, PendingApproval } from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { api } from "../lib/api";

type ChatBubble = {
  id: string;
  role: "user" | "assistant";
  content: string;
};

export function ChatPage() {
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
  }, []);

  const canSend = useMemo(() => draft.trim().length > 0 && !busy, [draft, busy]);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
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
      const message = err instanceof ApiError ? err.detail : "Chat request failed";
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="flex h-[calc(100vh-3rem)] flex-col rounded-[28px] border border-ink-900/10 bg-mist-50/85 shadow-panel backdrop-blur">
      <header className="border-b border-ink-900/10 px-6 py-5 md:px-8">
        <h1 className="font-display text-3xl font-semibold text-ink-950">Chat</h1>
        <p className="mt-1 text-sm text-ink-700">
          Ask about meetings, email, preferences, or request actions that need approval.
        </p>
      </header>

      <div className="flex-1 space-y-4 overflow-y-auto px-6 py-6 md:px-8">
        {messages.length === 0 && (
          <div className="rounded-3xl border border-dashed border-ink-900/15 bg-white/40 px-5 py-8 text-sm text-ink-700">
            Try: “What meetings do I have today?” or “Remember that I prefer async updates.”
          </div>
        )}
        {messages.map((message) => (
          <div
            key={message.id}
            className={[
              "max-w-3xl rounded-3xl px-4 py-3 text-sm leading-relaxed",
              message.role === "user"
                ? "ml-auto bg-ink-900 text-mist-50"
                : "bg-white/70 text-ink-900",
            ].join(" ")}
          >
            {message.content}
          </div>
        ))}
        {busy && (
          <div className="animate-pulse-soft text-sm text-moss-600">SuiteAssist is thinking…</div>
        )}
      </div>

      {pending.length > 0 && (
        <div className="border-t border-ink-900/10 bg-copper-500/10 px-6 py-4 text-sm md:px-8">
          {pending.length} pending approval{pending.length === 1 ? "" : "s"} — review them in
          Approvals.
        </div>
      )}

      {error && (
        <div className="border-t border-ink-900/10 bg-copper-500/15 px-6 py-3 text-sm text-copper-600 md:px-8">
          {error}
        </div>
      )}

      <form onSubmit={onSubmit} className="border-t border-ink-900/10 p-4 md:p-6">
        <div className="flex gap-3">
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            rows={2}
            placeholder="Message SuiteAssist…"
            className="min-h-[72px] flex-1 resize-none rounded-3xl border border-ink-900/10 bg-white/80 px-4 py-3 text-sm outline-none ring-moss-500 focus:ring-2"
          />
          <button
            type="submit"
            disabled={!canSend}
            className="rounded-3xl bg-moss-600 px-5 py-3 text-sm font-semibold text-mist-50 transition enabled:hover:bg-moss-700 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Send
          </button>
        </div>
      </form>
    </section>
  );
}
