import type {
  AuthorizeResponse,
  Briefing,
  BriefingSettings,
  ChatResponse,
  Conversation,
  GoogleStatus,
  MemoryItem,
  Message,
  PendingApproval,
} from "@suiteassist/types";

export type ApiClientOptions = {
  baseUrl: string;
  getUserId: () => string;
};

export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
    this.detail = detail;
  }
}

export function createApiClient(options: ApiClientOptions) {
  async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const userId = options.getUserId();
    if (!userId) {
      throw new ApiError(401, "User ID is required");
    }

    const headers = new Headers(init.headers || {});
    headers.set("X-User-Id", userId);
    if (init.body && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    const response = await fetch(`${options.baseUrl.replace(/\/$/, "")}${path}`, {
      ...init,
      headers,
    });

    const text = await response.text();
    let payload: unknown = null;
    if (text) {
      try {
        payload = JSON.parse(text);
      } catch {
        payload = text;
      }
    }

    if (!response.ok) {
      const detail =
        typeof payload === "object" &&
        payload &&
        "detail" in payload &&
        typeof (payload as { detail: unknown }).detail === "string"
          ? (payload as { detail: string }).detail
          : `Request failed (${response.status})`;
      throw new ApiError(response.status, detail);
    }

    return payload as T;
  }

  return {
    getGoogleStatus: () => request<GoogleStatus>("/api/v1/google/status"),
    startGoogleOAuth: () => request<AuthorizeResponse>("/api/v1/google/oauth/authorize"),
    disconnectGoogle: () =>
      request<{ user_id: string; connected: boolean }>("/api/v1/google/disconnect", {
        method: "DELETE",
      }),

    listConversations: () => request<Conversation[]>("/api/v1/conversations"),
    listMessages: (conversationId: number) =>
      request<Message[]>(`/api/v1/conversations/${conversationId}/messages`),
    checkWorkspaceAvailability: (workspaceId: string) => {
      const params = new URLSearchParams({ workspace_id: workspaceId });
      return request<{
        workspace_id: string;
        available: boolean;
        reason?: string | null;
        conversation_count?: number;
        approval_count?: number;
      }>(`/api/v1/workspaces/availability?${params.toString()}`);
    },
    chat: (message: string, conversationId?: number | null) =>
      request<ChatResponse>("/api/v1/chat", {
        method: "POST",
        body: JSON.stringify({
          message,
          conversation_id: conversationId ?? null,
        }),
      }),

    listApprovals: () => request<PendingApproval[]>("/api/v1/approvals"),
    approve: (id: number) =>
      request<PendingApproval>(`/api/v1/approvals/${id}/approve`, { method: "POST" }),
    reject: (id: number) =>
      request<PendingApproval>(`/api/v1/approvals/${id}/reject`, { method: "POST" }),

    listMemories: (query?: string) => {
      const params = new URLSearchParams({ semantic: "true", limit: "20" });
      if (query) params.set("query", query);
      return request<{ items: MemoryItem[] }>(`/api/v1/memories?${params.toString()}`);
    },

    getBriefingSettings: () => request<BriefingSettings>("/api/v1/briefing-settings"),
    updateBriefingSettings: (payload: Partial<BriefingSettings>) =>
      request<BriefingSettings>("/api/v1/briefing-settings", {
        method: "PUT",
        body: JSON.stringify(payload),
      }),
    listBriefings: () => request<Briefing[]>("/api/v1/briefings"),
    runBriefing: (force = true) =>
      request<Record<string, unknown>>("/api/v1/briefings/run", {
        method: "POST",
        body: JSON.stringify({ force }),
      }),
  };
}

export type ApiClient = ReturnType<typeof createApiClient>;
