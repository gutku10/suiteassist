const USER_ID_KEY = "suiteassist.userId";
const ONBOARDED_KEY = "suiteassist.onboarded";
const ONBOARDING_GOOGLE_KEY = "suiteassist.onboarding.google";

function createPendingId(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return `pending-${crypto.randomUUID()}`;
  }
  return `pending-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

/** Provisional id used only to start OAuth before Google email is known. */
export function getUserId(): string {
  const existing = localStorage.getItem(USER_ID_KEY);
  if (existing && existing.trim()) return existing.trim();
  const created = createPendingId();
  localStorage.setItem(USER_ID_KEY, created);
  return created;
}

/** Canonical identity: Google email (lowercased). */
export function setSignedInEmail(email: string): void {
  const next = email.trim().toLowerCase();
  if (!next) return;
  localStorage.setItem(USER_ID_KEY, next);
}

export function clearSession(): void {
  localStorage.removeItem(USER_ID_KEY);
  localStorage.removeItem(ONBOARDED_KEY);
  localStorage.removeItem(ONBOARDING_GOOGLE_KEY);
}

export function isOnboarded(): boolean {
  return localStorage.getItem(ONBOARDED_KEY) === "1";
}

export function completeOnboarding(): void {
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
