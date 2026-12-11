export type SlashSuggestion = {
  value: string;
  label: string;
  hint: string;
};

/** Suggestions shown when the chat draft starts with `/`. */
export const SLASH_SUGGESTIONS: SlashSuggestion[] = [
  { value: "/summary", label: "/summary", hint: "Gmail + Calendar today" },
  { value: "/summary important", label: "/summary important", hint: "Only high-signal items" },
  { value: "/summary tomorrow", label: "/summary tomorrow", hint: "Both for tomorrow" },
  { value: "/gmail", label: "/gmail", hint: "Gmail today" },
  { value: "/gmail important", label: "/gmail important", hint: "Important mail only" },
  { value: "/calendar", label: "/calendar", hint: "Calendar today" },
  { value: "/calendar important", label: "/calendar important", hint: "Key meetings only" },
];

export function filterSlashSuggestions(draft: string): SlashSuggestion[] {
  const text = draft.trimStart();
  if (!text.startsWith("/")) return [];
  if (text.includes("\n")) return [];
  const query = text.toLowerCase();
  return SLASH_SUGGESTIONS.filter((item) => item.value.startsWith(query));
}

export function completeSlashSuggestion(
  _draft: string,
  suggestion: SlashSuggestion,
): string {
  return suggestion.value;
}
