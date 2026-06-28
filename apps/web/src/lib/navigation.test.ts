import { describe, expect, it } from "vitest";

import { navigationItems, titleForPath } from "./navigation";

describe("navigationItems", () => {
  it("contains the primary research workspace routes", () => {
    expect(navigationItems.map((item) => item.href)).toEqual([
      "/",
      "/companies",
      "/filings",
      "/knowledge",
      "/financials",
      "/timeline",
      "/reports",
      "/admin"
    ]);
  });

  it("returns route titles from paths", () => {
    expect(titleForPath("/financials")).toBe("Financials");
    expect(titleForPath("/unknown")).toBe("Equity-AI");
  });
});

