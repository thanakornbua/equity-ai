"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { FormEvent, useState } from "react";

import { StatusBadge } from "@/components/ui/status-badge";
import { WorkspaceSection } from "@/components/ui/workspace-section";
import { createApiClient } from "@/lib/api";

const apiClient = createApiClient();

export function CompanySearch() {
  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const searchQuery = useQuery({
    queryKey: ["company-search", submittedQuery],
    queryFn: () => apiClient.searchCompanies({ query: { q: submittedQuery } }),
    enabled: submittedQuery.length > 0
  });
  const syncMutation = useMutation({
    mutationFn: (syncQuery: string) => apiClient.syncCompanyMetadata({ query: syncQuery })
  });

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmittedQuery(query.trim());
  }

  return (
    <div>
      <WorkspaceSection
        description="Search local company identities and SEC ticker metadata by ticker, CIK, or company name."
        title="Company lookup"
      >
        <form className="flex flex-col gap-3 sm:flex-row" onSubmit={onSubmit}>
          <input
            className="min-h-10 flex-1 rounded border border-border bg-panel px-3 text-sm outline-none focus:border-slate-500"
            onChange={(event) => setQuery(event.target.value)}
            placeholder="AAPL, 0000320193, or Apple"
            type="search"
            value={query}
          />
          <button className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white" type="submit">
            Search
          </button>
        </form>
      </WorkspaceSection>

      {searchQuery.isPending && submittedQuery ? (
        <StatusBadge label="Searching companies" tone="pending" />
      ) : null}
      {searchQuery.isError ? <StatusBadge label="Company search failed" tone="error" /> : null}

      {searchQuery.data ? (
        <WorkspaceSection
          description="SEC matches can be synced to persist company identity and recent filing metadata."
          title="Search results"
        >
          <div className="grid gap-4 lg:grid-cols-2">
            <ResultColumn
              emptyMessage="No local companies matched."
              items={searchQuery.data.data.local.map((company) => ({
                key: company.cik,
                title: company.legal_name,
                detail: `CIK ${company.cik}`,
                filingsHref: `/filings?company_id=${company.id}`
              }))}
              title="Local"
            />
            <div className="rounded border border-border bg-panel p-4">
              <h2 className="font-semibold">SEC matches</h2>
              <div className="mt-3 space-y-3">
                {searchQuery.data.data.sec_matches.length === 0 ? (
                  <p className="text-sm text-muted">No SEC matches returned.</p>
                ) : (
                  searchQuery.data.data.sec_matches.map((match) => (
                    <div className="rounded border border-border p-3" key={`${match.cik}-${match.ticker}`}>
                      <p className="font-medium">{match.legal_name}</p>
                      <p className="mt-1 text-sm text-muted">
                        {match.ticker} on {match.exchange} | CIK {match.cik}
                      </p>
                      <button
                        className="mt-3 rounded border border-border px-3 py-2 text-sm font-medium"
                        onClick={() => syncMutation.mutate(match.ticker)}
                        type="button"
                      >
                        Sync metadata
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </WorkspaceSection>
      ) : null}

      {syncMutation.isPending ? <StatusBadge label="Syncing SEC metadata" tone="pending" /> : null}
      {syncMutation.isError ? <StatusBadge label="SEC metadata sync failed" tone="error" /> : null}
      {syncMutation.data ? (
        <div className="flex items-center justify-between rounded border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-900">
          <span>Synced {syncMutation.data.data.company.legal_name}: {syncMutation.data.data.filings_synced} filings.</span>
          <Link
            className="ml-4 font-medium underline underline-offset-2"
            href={`/filings?company_id=${syncMutation.data.data.company.id}`}
          >
            View filings →
          </Link>
        </div>
      ) : null}
    </div>
  );
}

function ResultColumn({
  title,
  items,
  emptyMessage
}: {
  title: string;
  items: Array<{ key: string; title: string; detail: string; filingsHref?: string }>;
  emptyMessage: string;
}) {
  return (
    <div className="rounded border border-border bg-panel p-4">
      <h2 className="font-semibold">{title}</h2>
      <div className="mt-3 space-y-3">
        {items.length === 0 ? (
          <p className="text-sm text-muted">{emptyMessage}</p>
        ) : (
          items.map((item) => (
            <div className="rounded border border-border p-3" key={item.key}>
              <p className="font-medium">{item.title}</p>
              <p className="mt-1 text-sm text-muted">{item.detail}</p>
              {item.filingsHref ? (
                <Link className="mt-2 inline-block text-sm font-medium underline underline-offset-2" href={item.filingsHref}>
                  View filings →
                </Link>
              ) : null}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

