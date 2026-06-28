import { render, screen } from "@testing-library/react";
import React from "react";
import { describe, expect, it } from "vitest";

import { WorkspaceSection } from "./workspace-section";

describe("WorkspaceSection", () => {
  it("renders section title, description, and content", () => {
    render(
      <WorkspaceSection description="Source-backed research area" title="Knowledge">
        <p>Fact review queue</p>
      </WorkspaceSection>
    );

    expect(screen.getByRole("heading", { name: "Knowledge" })).toBeInTheDocument();
    expect(screen.getByText("Source-backed research area")).toBeInTheDocument();
    expect(screen.getByText("Fact review queue")).toBeInTheDocument();
  });
});
