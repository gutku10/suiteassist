import type { SlashSuggestion } from "@suiteassist/types";

type SlashSuggestListProps = {
  suggestions: SlashSuggestion[];
  activeIndex: number;
  onPick: (suggestion: SlashSuggestion) => void;
};

export function SlashSuggestList({
  suggestions,
  activeIndex,
  onPick,
}: SlashSuggestListProps) {
  if (suggestions.length === 0) return null;

  return (
    <div
      className="mb-2 overflow-hidden rounded-xl border border-ink-900/10 bg-white/95 shadow-panel"
      role="listbox"
      aria-label="Slash commands"
    >
      {suggestions.map((item, index) => (
        <button
          key={item.value}
          type="button"
          role="option"
          aria-selected={index === activeIndex}
          onMouseDown={(event) => {
            event.preventDefault();
            onPick(item);
          }}
          className={[
            "flex w-full items-center justify-between gap-2 px-3 py-2 text-left text-[11px] transition",
            index === activeIndex ? "bg-moss-600/10 text-ink-950" : "text-ink-800 hover:bg-ink-900/5",
          ].join(" ")}
        >
          <span className="font-medium">{item.label}</span>
          <span className="text-[10px] text-ink-700">{item.hint}</span>
        </button>
      ))}
      <p className="border-t border-ink-900/10 px-3 py-1.5 text-[10px] text-ink-700">
        Tab autocomplete · ↑↓ suggestions · ↑ at start recalls previous
      </p>
    </div>
  );
}
