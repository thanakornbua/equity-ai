import Link from "next/link";

import { StatusBadge } from "@/components/ui/status-badge";
import { WorkspaceSection } from "@/components/ui/workspace-section";

export default function HomePage() {
  return (
    <div>
      <div className="mb-4 flex flex-wrap items-center gap-2">
        <StatusBadge label="Local-first" tone="ready" />
        <StatusBadge label="No company selected" tone="neutral" />
      </div>

      <WorkspaceSection
        description="Start from a company identity, then move through filings, knowledge, financials, timeline, and reports."
        title="Research workspace"
      >
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {[
            ["Companies", "/companies", "Add or select issuer identities."],
            ["Filings", "/filings", "Browse source documents after ingestion."],
            ["Knowledge", "/knowledge", "Review source-backed facts and citations."],
            ["Financials", "/financials", "Inspect statements and period metrics."],
            ["Timeline", "/timeline", "Track material events over time."],
            ["Reports", "/reports", "Prepare English and Thai publications."]
          ].map(([label, href, description]) => (
            <Link
              className="rounded border border-border bg-panel p-4 text-sm hover:border-slate-400"
              href={href}
              key={href}
            >
              <span className="font-semibold">{label}</span>
              <span className="mt-1 block leading-6 text-muted">{description}</span>
            </Link>
          ))}
        </div>
      </WorkspaceSection>
    </div>
  );
}

