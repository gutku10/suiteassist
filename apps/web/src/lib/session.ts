const USER_ID_KEY = "suiteassist.userId";
const ONBOARDED_KEY = "suiteassist.onboarded";
const ONBOARDING_GOOGLE_KEY = "suiteassist.onboarding.google";

function createUserId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `user-${crypto.randomUUID()}`;
  }
  return `user-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

/** Stable per-browser workspace id. Auto-created for unknown evaluators. */
export function getUserId(): string {
  const existing = localStorage.getItem(USER_ID_KEY);
  if (existing && existing.trim()) return existing.trim();
  const created = createUserId();
  localStorage.setItem(USER_ID_KEY, created);
  return created;
}

export function setUserId(userId: string): void {
  const next = userId.trim() || createUserId();
  localStorage.setItem(USER_ID_KEY, next);
}

export function hasStoredUserId(): boolean {
  const existing = localStorage.getItem(USER_ID_KEY);
  return Boolean(existing && existing.trim());
}

export function isOnboarded(): boolean {
  return localStorage.getItem(ONBOARDED_KEY) === "1";
}

export function completeOnboarding(): void {
  // Ensure a workspace id exists before marking onboarded.
  getUserId();
  localStorage.setItem(ONBOARDED_KEY, "1");
  localStorage.removeItem(ONBOARDING_GOOGLE_KEY);
}

export function resetOnboarding(): void {
  localStorage.removeItem(ONBOARDED_KEY);
  localStorage.removeItem(ONBOARDING_GOOGLE_KEY);
}

export function markOnboardingGoogleReturn(): void {
  localStorage.setItem(ONBOARDING_GOOGLE_KEY, "1");
}

export function consumeOnboardingGoogleReturn(): boolean {
  const pending = localStorage.getItem(ONBOARDING_GOOGLE_KEY) === "1";
  localStorage.removeItem(ONBOARDING_GOOGLE_KEY);
  return pending;
}
