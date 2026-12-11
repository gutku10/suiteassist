export {
  approvalTitle,
  describeApproval,
  type ApprovalDisplay,
  type ApprovalField,
} from "./approvalDisplay";

export {
  SLASH_SUGGESTIONS,
  completeSlashSuggestion,
  filterSlashSuggestions,
  type SlashSuggestion,
} from "./slashCommands";

export {
  appendComposerHistory,
  canRecallComposerHistory,
  draftForHistoryIndex,
  stepComposerHistory,
} from "./composerHistory";

export type GoogleStatus = {
  user_id: string;
  connected: boolean;
  google_email?: string | null;
  google_name?: string | null;
  scopes?: string[];
  token_expiry?: string | null;
  updated_at?: string | null;
};

export type Message = {
  id: number;
  conversation_id: number;
  role: "user" | "assistant" | string;
  content: string;
  created_at: string;
};

export type PendingApproval = {
  id: number;
  action_type: string;
  payload: Record<string, unknown>;
  status: string;
  created_at?: string | null;
  conversation_id?: number | null;
  result?: Record<string, unknown> | null;
};

export type ChatResponse = {
  conversation_id: number;
  message: Message;
  pending_approvals: PendingApproval[];
  tool_trace: string[];
  extracted_memories?: Array<Record<string, unknown>>;
};

export type Conversation = {
  id: number;
  user_id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
};

export type MemoryItem = {
  id: number;
  user_id: string;
  memory_type: string;
  content: string;
  source?: string | null;
  confidence?: number | null;
  created_at?: string | null;
  updated_at?: string | null;
  score?: number | null;
};

export type Briefing = {
  id: number;
  user_id: string;
  run_date: string;
  subject: string;
  body: string;
  email_message_id?: string | null;
  payload?: Record<string, unknown> | null;
  created_at: string;
};

export type BriefingSettings = {
  user_id: string;
  timezone: string;
  enabled: boolean;
  send_hour: number;
  send_minute: number;
  send_to_email: string | null;
  created_at: string;
  updated_at: string;
};

export type AuthorizeResponse = {
  authorization_url: string;
  state: string;
  user_id: string;
};
