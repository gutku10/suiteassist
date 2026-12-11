import { createApiClient } from "@suiteassist/api-client";
import { getApiBaseUrl, getUserId } from "./session";

export function createExtensionApi() {
  return createApiClient({
    baseUrl: getApiBaseUrl(),
    getUserId,
  });
}

export type ExtensionApi = ReturnType<typeof createExtensionApi>;
