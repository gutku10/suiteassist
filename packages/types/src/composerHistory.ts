/**
 * Shell-style composer history helpers for chat Up/Down arrow recall.
 * Index -1 means the live draft (not browsing history).
 */

export function stepComposerHistory(
  historyLength: number,
  index: number,
  direction: "up" | "down",
): number {
  if (historyLength <= 0) return -1;
  if (direction === "up") {
    if (index < 0) return historyLength - 1;
    return Math.max(0, index - 1);
  }
  if (index < 0) return -1;
  if (index >= historyLength - 1) return -1;
  return index + 1;
}

export function draftForHistoryIndex(
  history: string[],
  index: number,
  liveDraft: string,
): string {
  if (index < 0) return liveDraft;
  return history[index] ?? liveDraft;
}

/** Prefer history when caret is at the start (so multi-line ↑ still works). */
export function canRecallComposerHistory(
  selectionStart: number,
  selectionEnd: number,
): boolean {
  return selectionStart === 0 && selectionEnd === 0;
}

export function appendComposerHistory(history: string[], command: string): string[] {
  const trimmed = command.trim();
  if (!trimmed) return history;
  if (history.length > 0 && history[history.length - 1] === trimmed) {
    return history;
  }
  return [...history, trimmed];
}
