import { createApiClient } from "@suiteassist/api-client";
import { getApiBaseUrl, getUserId } from "./session";

export function createMobileApi() {
  return createApiClient({
    baseUrl: getApiBaseUrl(),
    getUserId,
  });
}

export type MobileApi = ReturnType<typeof createMobileApi>;
