import { describe, expect, it } from "vitest";

import { ApiClient } from "../src/generated";

describe("ApiClient", () => {
  it("requests admin model status through the configured base URL", async () => {
    const requests: string[] = [];
    const client = new ApiClient({
      baseUrl: "http://localhost:8000",
      fetcher: async (input) => {
        requests.push(String(input));
        return new Response(
          JSON.stringify({
            data: {
              provider: "disabled",
              configured: false,
              details: { local_first: true }
            },
            meta: { trace_id: "trace-test", warnings: [] },
            errors: []
          }),
          {
            status: 200,
            headers: { "content-type": "application/json" }
          }
        );
      }
    });

    const response = await client.getAdminModelStatus();

    expect(requests).toEqual(["http://localhost:8000/api/v1/admin/models"]);
    expect(response.data.provider).toBe("disabled");
    expect(response.meta.trace_id).toBe("trace-test");
  });
});

