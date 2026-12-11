import AsyncStorage from "@react-native-async-storage/async-storage";

const USER_ID_KEY = "suiteassist.userId";
const API_BASE_KEY = "suiteassist.apiBaseUrl";
const DEFAULT_USER_ID = "demo-user";
const DEFAULT_API_BASE =
  process.env.EXPO_PUBLIC_API_BASE_URL?.trim() || "http://localhost:8000";

type SessionSnapshot = {
  userId: string;
  apiBaseUrl: string;
};

let cache: SessionSnapshot = {
  userId: DEFAULT_USER_ID,
  apiBaseUrl: DEFAULT_API_BASE,
};

export async function loadSession(): Promise<SessionSnapshot> {
  const [[, userId], [, apiBaseUrl]] = await AsyncStorage.multiGet([
    USER_ID_KEY,
    API_BASE_KEY,
  ]);
  cache = {
    userId: (userId || DEFAULT_USER_ID).trim() || DEFAULT_USER_ID,
    apiBaseUrl: (apiBaseUrl || DEFAULT_API_BASE).trim() || DEFAULT_API_BASE,
  };
  return cache;
}

export function getUserId(): string {
  return cache.userId;
}

export function getApiBaseUrl(): string {
  return cache.apiBaseUrl;
}

export async function setUserId(userId: string): Promise<void> {
  cache.userId = userId.trim() || DEFAULT_USER_ID;
  await AsyncStorage.setItem(USER_ID_KEY, cache.userId);
}

export async function setApiBaseUrl(apiBaseUrl: string): Promise<void> {
  cache.apiBaseUrl = apiBaseUrl.trim() || DEFAULT_API_BASE;
  await AsyncStorage.setItem(API_BASE_KEY, cache.apiBaseUrl);
}

export { DEFAULT_API_BASE, DEFAULT_USER_ID };
