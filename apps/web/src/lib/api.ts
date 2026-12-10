import { createApiClient } from "@suiteassist/api-client";
import { getUserId } from "./session";

const baseUrl = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const api = createApiClient({
  baseUrl,
  getUserId,
});

export { baseUrl as apiBaseUrl };
