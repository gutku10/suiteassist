import type { ReactNode } from "react";
import type { PanelTab } from "../App";
import { getUserId } from "../lib/session";

const tabs: { id: PanelTab; label: string }[] = [
  { id: "chat", label: "Chat" },
  { id: "approvals", label: "Approvals" },
  { id: "briefings", label: "Briefings" },
  { id: "settings", label: "Settings" },
];

type ShellProps = {
  tab: PanelTab;
  onTabChange: (tab: PanelTab) => void;
  children: ReactNode;
  unseenBriefings?: number;
  banner?: string | null;
  onOpenBriefings?: () => void;
  onDismissBanner?: () => void;
};

export function Shell({
  tab,
  onTabChange,
  children,
  unseenBriefings = 0,
  banner = null,
  onOpenBriefings,
  onDismissBanner,
}: ShellProps) {
  return (
    <div className="flex h-full min-h-full flex-col bg-atmosphere text-ink-900">
      <header className="animate-rise border-b border-ink-900/10 bg-mist-50/80 px-4 py-4 backdrop-blur">
        <p className="font-display text-2xl font-semibold tracking-tight text-ink-950">
          SuiteAssist
        </p>
        <p className="mt-1 text-xs leading-relaxed text-ink-700">
          Side panel for chat, approvals, and briefing history — same gateway identity.
        </p>
        <nav className="mt-4 flex flex-wrap gap-2">
          {tabs.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => onTabChange(item.id)}
              className={[
                "rounded-2xl px-3 py-2 text-xs font-semibold transition",
                tab === item.id
                  ? "bg-ink-900 text-mist-50"
                  : "bg-white/50 text-ink-800 hover:bg-ink-900/5",
              ].join(" ")}
            >
              {item.label}
              {item.id === "briefings" && unseenBriefings > 0 && tab !== "briefings" ? (
                <span className="ml-2 rounded-full bg-copper-500 px-1.5 py-0.5 text-[10px] text-white">
                  {unseenBriefings}
                </span>
              ) : null}
            </button>
          ))}
        </nav>
        <p className="mt-3 text-[11px] text-ink-700">
          Signed in as <span className="font-medium text-ink-900">{getUserId()}</span>
        </p>
      </header>
      {banner ? (
        <div className="mx-3 mt-3 flex items-center justify-between gap-2 rounded-2xl border border-moss-600/20 bg-moss-600/10 px-3 py-2 text-xs">
          <button type="button" className="text-left font-medium" onClick={onOpenBriefings}>
            {banner}
          </button>
          <button type="button" className="text-ink-700" onClick={onDismissBanner}>
            Dismiss
          </button>
        </div>
      ) : null}
      <main className="animate-rise min-h-0 flex-1 overflow-y-auto p-3 delay-75">{children}</main>
    </div>
  );
}
