import { describe, expect, it } from "vitest";

import { createApiClient } from "./api";

describe("createApiClient", () => {
  it("creates a client that can call generated API methods", async () => {
    const requestedUrls: string[] = [];
    const client = createApiClient(async (input) => {
      requestedUrls.push(String(input));
      return new Response(
        JSON.stringify({
          data: {
            provider: "disabled",
            configured: false,
            details: { local_first: true }
          },
          meta: { trace_id: "trace-web", warnings: [] },
          errors: []
        }),
        { status: 200 }
      );
    });

    const response = await client.getAdminModelStatus();

    expect(requestedUrls[0]).toContain("/api/v1/admin/models");
    expect(response.meta.trace_id).toBe("trace-web");
  });
});

