import { FormEvent, KeyboardEvent, useEffect, useMemo, useRef, useState } from "react";
import {
  appendComposerHistory,
  approvalTitle,
  canRecallComposerHistory,
  completeSlashSuggestion,
  draftForHistoryIndex,
  filterSlashSuggestions,
  stepComposerHistory,
  type Message,
  type PendingApproval,
  type SlashSuggestion,
} from "@suiteassist/types";
import { ApiError } from "@suiteassist/api-client";
import { ApprovalDetails } from "../components/ApprovalDetails";
import { MarkdownMessage } from "../components/MarkdownMessage";
import { SlashSuggestList } from "../components/SlashSuggestList";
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
  const [busyApprovalId, setBusyApprovalId] = useState<number | null>(null);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [slashIndex, setSlashIndex] = useState(0);
  const [commandHistory, setCommandHistory] = useState<string[]>([]);
  const [historyIndex, setHistoryIndex] = useState(-1);
  const [liveDraft, setLiveDraft] = useState("");
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  const slashSuggestions = useMemo(() => filterSlashSuggestions(draft), [draft]);

  useEffect(() => {
    setSlashIndex(0);
  }, [draft]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, busy, pending, loadingHistory]);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [conversations, approvals] = await Promise.all([
          api.listConversations(),
          api.listApprovals(),
        ]);
        if (cancelled) return;
        setPending(approvals);
        if (conversations.length === 0) {
          setLoadingHistory(false);
          return;
        }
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
        setCommandHistory(
          history
            .filter((item: Message) => item.role === "user" && item.content.trim())
            .map((item: Message) => item.content.trim()),
        );
      } catch {
        // Fresh session is fine.
      } finally {
        if (!cancelled) setLoadingHistory(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const canSend = useMemo(() => draft.trim().length > 0 && !busy, [draft, busy]);

  async function sendMessage(raw: string) {
    const content = raw.trim();
    if (!content || busy) return;
    setDraft("");
    setHistoryIndex(-1);
    setLiveDraft("");
    setCommandHistory((current) => appendComposerHistory(current, content));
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
      const fromChat = response.pending_approvals || [];
      setPending(fromChat);
      // Keep Approvals tab in sync even if chat payload was empty/stale.
      try {
        setPending(await api.listApprovals());
      } catch {
        setPending(fromChat);
      }
    } catch (err) {
      const message = err instanceof ApiError ? err.detail : "Chat request failed";
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (!canSend) return;
    await sendMessage(draft);
  }

  function applySlashSuggestion(suggestion: SlashSuggestion) {
    setDraft(completeSlashSuggestion(draft, suggestion));
    setSlashIndex(0);
    setHistoryIndex(-1);
  }

  function onComposerKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (!busy && draft.trim()) void sendMessage(draft);
      return;
    }

    if (slashSuggestions.length > 0) {
      if (event.key === "Tab") {
        event.preventDefault();
        const suggestion = slashSuggestions[slashIndex] || slashSuggestions[0];
        if (suggestion) applySlashSuggestion(suggestion);
        return;
      }
      if (event.key === "ArrowDown") {
        event.preventDefault();
        setSlashIndex((index) => (index + 1) % slashSuggestions.length);
        return;
      }
      if (event.key === "ArrowUp") {
        event.preventDefault();
        setSlashIndex((index) => (index - 1 + slashSuggestions.length) % slashSuggestions.length);
        return;
      }
    }

    if (event.key === "ArrowUp" || event.key === "ArrowDown") {
      const target = event.currentTarget;
      const browsing = historyIndex >= 0;
      const recallUp =
        event.key === "ArrowUp" &&
        commandHistory.length > 0 &&
        canRecallComposerHistory(target.selectionStart, target.selectionEnd);
      const recallDown = event.key === "ArrowDown" && browsing;
      if (!recallUp && !recallDown) return;

      event.preventDefault();
      const nextIndex = stepComposerHistory(
        commandHistory.length,
        historyIndex,
        event.key === "ArrowUp" ? "up" : "down",
      );
      const preserved = historyIndex < 0 ? draft : liveDraft;
      if (historyIndex < 0 && nextIndex >= 0) {
        setLiveDraft(draft);
      }
      setHistoryIndex(nextIndex);
      setDraft(draftForHistoryIndex(commandHistory, nextIndex, preserved));
    }
  }

  async function onApprove(id: number) {
    setBusyApprovalId(id);
    setError(null);
    try {
      await api.approve(id);
      setPending((current) => current.filter((item) => item.id !== id));
      setMessages((current) => [
        ...current,
        {
          id: `approval-${id}`,
          role: "assistant",
          content: `Approved action #${id}.`,
        },
      ]);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Approve failed");
    } finally {
      setBusyApprovalId(null);
    }
  }

  async function onReject(id: number) {
    setBusyApprovalId(id);
    setError(null);
    try {
      await api.reject(id);
      setPending((current) => current.filter((item) => item.id !== id));
      setMessages((current) => [
        ...current,
        {
          id: `reject-${id}`,
          role: "assistant",
          content: `Rejected action #${id}.`,
        },
      ]);
    } catch (err) {
      setError(err instanceof ApiError ? err.detail : "Reject failed");
    } finally {
      setBusyApprovalId(null);
    }
  }

  return (
    <section className="flex h-[calc(100vh-3rem)] flex-col rounded-[28px] border border-ink-900/10 bg-mist-50/85 shadow-panel backdrop-blur">
      <header className="border-b border-ink-900/10 px-6 py-5 md:px-8">
        <h1 className="font-display text-3xl font-semibold text-ink-950">Chat</h1>
        <p className="mt-1 text-sm text-ink-700">
          Type <code>/</code> for commands — <code>/summary</code>, <code>/gmail</code>,{" "}
          <code>/calendar</code> — then Tab to autocomplete.
        </p>
      </header>

      <div className="flex-1 space-y-4 overflow-y-auto px-6 py-6 md:px-8">
        {loadingHistory && messages.length === 0 && (
          <div className="animate-pulse-soft text-sm text-ink-700">Loading conversation…</div>
        )}
        {!loadingHistory && messages.length === 0 && (
          <div className="rounded-3xl border border-dashed border-ink-900/15 bg-white/40 px-5 py-8 text-sm text-ink-700">
            Try <code>/summary</code>, <code>/gmail tomorrow</code>, or “Remember that I prefer
            async updates.”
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
            {message.role === "assistant" ? (
              <MarkdownMessage content={message.content} tone="assistant" />
            ) : (
              <MarkdownMessage content={message.content} tone="user" />
            )}
          </div>
        ))}
        {busy && (
          <div className="animate-pulse-soft text-sm text-moss-600">SuiteAssist is thinking…</div>
        )}
        <div ref={messagesEndRef} aria-hidden="true" />
      </div>

      {pending.length > 0 && (
        <div className="space-y-3 border-t border-ink-900/10 bg-copper-500/10 px-6 py-4 md:px-8">
          {pending.map((item) => (
            <div
              key={item.id}
              className="rounded-2xl border border-ink-900/10 bg-mist-50/90 p-4"
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <p className="text-sm font-semibold text-ink-900">
                    {approvalTitle(item.action_type)}
                  </p>
                  <p className="mt-0.5 text-xs text-ink-700">Approval #{item.id}</p>
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    disabled={busyApprovalId === item.id}
                    onClick={() => void onApprove(item.id)}
                    className="rounded-2xl bg-moss-600 px-4 py-2 text-sm font-semibold text-mist-50 disabled:opacity-50"
                  >
                    Approve
                  </button>
                  <button
                    type="button"
                    disabled={busyApprovalId === item.id}
                    onClick={() => void onReject(item.id)}
                    className="rounded-2xl border border-ink-900/15 px-4 py-2 text-sm font-medium disabled:opacity-50"
                  >
                    Reject
                  </button>
                </div>
              </div>
              <ApprovalDetails
                actionType={item.action_type}
                payload={item.payload}
                compact
              />
            </div>
          ))}
        </div>
      )}

      {error && (
        <div className="border-t border-ink-900/10 bg-copper-500/15 px-6 py-3 text-sm text-copper-600 md:px-8">
          {error}
        </div>
      )}

      <form onSubmit={onSubmit} className="border-t border-ink-900/10 p-4 md:p-6">
        <div className="mb-3 flex flex-wrap gap-2">
          {[
            { label: "Summary", command: "/summary" },
            { label: "Important", command: "/summary important" },
            { label: "Gmail", command: "/gmail" },
            { label: "Calendar", command: "/calendar" },
          ].map((chip) => (
            <button
              key={chip.command}
              type="button"
              disabled={busy}
              onClick={() => void sendMessage(chip.command)}
              className="rounded-full border border-ink-900/15 bg-white/70 px-3 py-1.5 text-xs font-medium text-ink-800 transition hover:bg-ink-900/5 disabled:opacity-50"
            >
              {chip.label}
            </button>
          ))}
        </div>
        <SlashSuggestList
          suggestions={slashSuggestions}
          activeIndex={slashIndex}
          onPick={applySlashSuggestion}
        />
        <div className="flex gap-3">
          <textarea
            value={draft}
            onChange={(event) => {
              setDraft(event.target.value);
              setHistoryIndex(-1);
              setLiveDraft("");
            }}
            onKeyDown={onComposerKeyDown}
            rows={2}
            placeholder="Type / for commands… ↑ previous · Enter send · Shift+Enter newline"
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
