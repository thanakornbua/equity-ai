"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FormEvent, useState } from "react";

import { StatusBadge } from "@/components/ui/status-badge";
import { WorkspaceSection } from "@/components/ui/workspace-section";
import { createApiClient } from "@/lib/api";

const apiClient = createApiClient();

const TAXONOMY_LABELS: Record<string, string> = {
  "us-gaap": "US GAAP",
  "dei": "DEI",
  "ifrs-full": "IFRS",
};

function formatValue(value: string, unit: string, numericValue: number | null): string {
  if (numericValue === null) return value;
  if (unit === "USD") {
    if (Math.abs(numericValue) >= 1_000_000_000) return `$${(numericValue / 1_000_000_000).toFixed(2)}B`;
    if (Math.abs(numericValue) >= 1_000_000) return `$${(numericValue / 1_000_000).toFixed(1)}M`;
    return `$${numericValue.toLocaleString()}`;
  }
  if (unit === "shares") {
    if (Math.abs(numericValue) >= 1_000_000_000) return `${(numericValue / 1_000_000_000).toFixed(2)}B shares`;
    if (Math.abs(numericValue) >= 1_000_000) return `${(numericValue / 1_000_000).toFixed(1)}M shares`;
  }
  return value;
}

export function XbrlFactsBrowser({ initialFilingId }: { initialFilingId?: number }) {
  const [filingIdInput, setFilingIdInput] = useState(initialFilingId ? String(initialFilingId) : "");
  const [filingId, setFilingId] = useState<number | null>(initialFilingId ?? null);
  const [taxonomy, setTaxonomy] = useState<string>("");
  const [conceptFilter, setConceptFilter] = useState<string>("");
  const [appliedConcept, setAppliedConcept] = useState<string>("");
  const queryClient = useQueryClient();

  const filingsFactsQuery = useQuery({
    queryKey: ["xbrl-facts", filingId, taxonomy, appliedConcept],
    queryFn: () =>
      apiClient.listXbrlFacts({
        filing_id: filingId ?? 0,
        query: {
          taxonomy: taxonomy || undefined,
          concept: appliedConcept || undefined,
          limit: 200,
        },
      }),
    enabled: filingId !== null,
  });

  const extractMutation = useMutation({
    mutationFn: (id: number) => apiClient.extractXbrlFacts({ filing_id: id }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["xbrl-facts", filingId] });
      queryClient.invalidateQueries({ queryKey: ["company-filings"] });
    },
  });

  function onFilingSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = Number.parseInt(filingIdInput, 10);
    if (Number.isFinite(parsed) && parsed > 0) {
      setFilingId(parsed);
      setAppliedConcept("");
      setConceptFilter("");
    }
  }

  function onFilterSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setAppliedConcept(conceptFilter);
  }

  const facts = filingsFactsQuery.data?.data ?? [];
  const taxonomies = [...new Set(facts.map((f) => f.taxonomy))].sort();

  return (
    <div>
      <WorkspaceSection
        description="Enter a filing ID (from the Filings browser) to view or extract XBRL facts."
        title="XBRL facts browser"
      >
        <form className="flex flex-col gap-3 sm:flex-row" onSubmit={onFilingSubmit}>
          <input
            className="min-h-10 flex-1 rounded border border-border bg-panel px-3 text-sm outline-none focus:border-slate-500"
            inputMode="numeric"
            onChange={(event) => setFilingIdInput(event.target.value)}
            placeholder="Filing ID"
            value={filingIdInput}
          />
          <button className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white" type="submit">
            Load facts
          </button>
          {filingId !== null && (
            <button
              className="rounded bg-emerald-700 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
              disabled={extractMutation.isPending}
              onClick={() => extractMutation.mutate(filingId)}
              type="button"
            >
              {extractMutation.isPending ? "Extracting…" : "Extract XBRL"}
            </button>
          )}
        </form>

        {extractMutation.isSuccess && (
          <div className="mt-2 text-sm text-emerald-700">
            Extracted {extractMutation.data.data.facts_created} facts.
          </div>
        )}
        {extractMutation.isError && <StatusBadge label="Extraction failed" tone="error" />}
      </WorkspaceSection>

      {filingId !== null && facts.length > 0 && (
        <WorkspaceSection
          description={`${facts.length} facts loaded${appliedConcept ? ` · filtered by "${appliedConcept}"` : ""}`}
          title="Facts"
        >
          <div className="mb-3 flex flex-col gap-2 sm:flex-row">
            <select
              className="rounded border border-border bg-panel px-3 py-2 text-sm outline-none focus:border-slate-500"
              onChange={(e) => setTaxonomy(e.target.value)}
              value={taxonomy}
            >
              <option value="">All taxonomies</option>
              {taxonomies.map((t) => (
                <option key={t} value={t}>
                  {TAXONOMY_LABELS[t] ?? t}
                </option>
              ))}
            </select>

            <form className="flex flex-1 gap-2" onSubmit={onFilterSubmit}>
              <input
                className="min-h-9 flex-1 rounded border border-border bg-panel px-3 text-sm outline-none focus:border-slate-500"
                onChange={(e) => setConceptFilter(e.target.value)}
                placeholder="Filter by concept name…"
                value={conceptFilter}
              />
              <button className="rounded border border-border bg-panel px-3 py-1 text-xs text-muted hover:bg-slate-50" type="submit">
                Filter
              </button>
            </form>
          </div>

          <div className="overflow-auto rounded border border-border bg-panel">
            <table className="w-full border-collapse text-left text-sm">
              <thead className="bg-slate-50 text-muted">
                <tr>
                  <th className="border-b border-border px-3 py-2">Taxonomy</th>
                  <th className="border-b border-border px-3 py-2">Concept</th>
                  <th className="border-b border-border px-3 py-2">Label</th>
                  <th className="border-b border-border px-3 py-2 text-right">Value</th>
                  <th className="border-b border-border px-3 py-2">Period</th>
                  <th className="border-b border-border px-3 py-2">FP</th>
                </tr>
              </thead>
              <tbody>
                {facts
                  .filter((f) => !taxonomy || f.taxonomy === taxonomy)
                  .map((fact) => (
                    <tr className="border-b border-border last:border-b-0 hover:bg-slate-50" key={fact.id}>
                      <td className="px-3 py-2">
                        <span className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-xs">
                          {TAXONOMY_LABELS[fact.taxonomy] ?? fact.taxonomy}
                        </span>
                      </td>
                      <td className="max-w-[220px] truncate px-3 py-2 font-mono text-xs" title={fact.concept}>
                        {fact.concept}
                      </td>
                      <td className="max-w-[180px] truncate px-3 py-2 text-muted" title={fact.label ?? ""}>
                        {fact.label ?? "-"}
                      </td>
                      <td className="px-3 py-2 text-right font-medium tabular-nums">
                        {formatValue(fact.value, fact.unit, fact.numeric_value)}
                      </td>
                      <td className="px-3 py-2 text-xs text-muted">
                        {fact.period_start
                          ? `${fact.period_start} → ${fact.period_end}`
                          : fact.period_end}
                      </td>
                      <td className="px-3 py-2 text-xs">
                        {fact.fiscal_period ?? "-"} {fact.fiscal_year ?? ""}
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </WorkspaceSection>
      )}

      {filingId !== null && filingsFactsQuery.isSuccess && facts.length === 0 && (
        <WorkspaceSection description="" title="Facts">
          <p className="text-sm text-muted">
            No XBRL facts found. Click <strong>Extract XBRL</strong> to fetch from SEC.
          </p>
        </WorkspaceSection>
      )}

      {filingsFactsQuery.isError && <StatusBadge label="Unable to load facts" tone="error" />}
    </div>
  );
}
