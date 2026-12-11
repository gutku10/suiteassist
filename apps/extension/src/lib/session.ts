const USER_ID_KEY = "suiteassist.userId";
const API_BASE_KEY = "suiteassist.apiBaseUrl";
const ONBOARDED_KEY = "suiteassist.onboarded";
const DEFAULT_API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

type SessionSnapshot = {
  userId: string;
  apiBaseUrl: string;
  onboarded: boolean;
};

function createUserId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `user-${crypto.randomUUID()}`;
  }
  return `user-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

let cache: SessionSnapshot = {
  userId: "",
  apiBaseUrl: DEFAULT_API_BASE,
  onboarded: false,
};

function hasChromeStorage(): boolean {
  return typeof chrome !== "undefined" && !!chrome.storage?.local;
}

async function persistUserId(userId: string): Promise<void> {
  if (hasChromeStorage()) {
    await chrome.storage.local.set({ [USER_ID_KEY]: userId });
  }
  localStorage.setItem(USER_ID_KEY, userId);
}

export async function loadSession(): Promise<SessionSnapshot> {
  if (hasChromeStorage()) {
    const stored = await chrome.storage.local.get([USER_ID_KEY, API_BASE_KEY, ONBOARDED_KEY]);
    let userId = String(stored[USER_ID_KEY] || "").trim();
    if (!userId) {
      userId = createUserId();
      await chrome.storage.local.set({ [USER_ID_KEY]: userId });
    }
    cache = {
      userId,
      apiBaseUrl:
        String(stored[API_BASE_KEY] || DEFAULT_API_BASE).trim() || DEFAULT_API_BASE,
      onboarded: String(stored[ONBOARDED_KEY] || "") === "1",
    };
    return cache;
  }

  let userId = (localStorage.getItem(USER_ID_KEY) || "").trim();
  if (!userId) {
    userId = createUserId();
    localStorage.setItem(USER_ID_KEY, userId);
  }
  const apiBaseUrl = localStorage.getItem(API_BASE_KEY) || DEFAULT_API_BASE;
  cache = {
    userId,
    apiBaseUrl: apiBaseUrl.trim() || DEFAULT_API_BASE,
    onboarded: localStorage.getItem(ONBOARDED_KEY) === "1",
  };
  return cache;
}

export function getUserId(): string {
  if (!cache.userId) {
    cache.userId = createUserId();
    void persistUserId(cache.userId);
  }
  return cache.userId;
}

export function getApiBaseUrl(): string {
  return cache.apiBaseUrl || DEFAULT_API_BASE;
}

export function isOnboarded(): boolean {
  return cache.onboarded;
}

export async function setUserId(userId: string): Promise<void> {
  cache.userId = userId.trim() || createUserId();
  await persistUserId(cache.userId);
}

export async function setApiBaseUrl(apiBaseUrl: string): Promise<void> {
  cache.apiBaseUrl = apiBaseUrl.trim() || DEFAULT_API_BASE;
  if (hasChromeStorage()) {
    await chrome.storage.local.set({ [API_BASE_KEY]: cache.apiBaseUrl });
    return;
  }
  localStorage.setItem(API_BASE_KEY, cache.apiBaseUrl);
}

export async function completeOnboarding(): Promise<void> {
  if (!cache.userId) {
    cache.userId = createUserId();
    await persistUserId(cache.userId);
  }
  cache.onboarded = true;
  if (hasChromeStorage()) {
    await chrome.storage.local.set({ [ONBOARDED_KEY]: "1" });
    return;
  }
  localStorage.setItem(ONBOARDED_KEY, "1");
}

export async function resetOnboarding(): Promise<void> {
  cache.onboarded = false;
  if (hasChromeStorage()) {
    await chrome.storage.local.remove(ONBOARDED_KEY);
    return;
  }
  localStorage.removeItem(ONBOARDED_KEY);
}
