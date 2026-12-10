const USER_ID_KEY = "suiteassist.userId";
const DEFAULT_USER_ID = "demo-user";

export function getUserId(): string {
  const existing = localStorage.getItem(USER_ID_KEY);
  if (existing && existing.trim()) return existing.trim();
  localStorage.setItem(USER_ID_KEY, DEFAULT_USER_ID);
  return DEFAULT_USER_ID;
}

export function setUserId(userId: string): void {
  localStorage.setItem(USER_ID_KEY, userId.trim() || DEFAULT_USER_ID);
}
