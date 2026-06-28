import { ApiClient } from "@equity-ai/api-client";

export const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export function createApiClient(fetcher?: typeof fetch): ApiClient {
  const normalizedBaseUrl = apiBaseUrl.replace(/\/api\/v1\/?$/, "");
  return new ApiClient({
    baseUrl: normalizedBaseUrl,
    fetcher
  });
}
