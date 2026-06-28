"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { FormEvent, useState } from "react";

import { StatusBadge } from "@/components/ui/status-badge";
import { WorkspaceSection } from "@/components/ui/workspace-section";
import { createApiClient } from "@/lib/api";

const apiClient = createApiClient();

const STATUS_TONE: Record<string, "ready" | "pending" | "error" | "neutral"> = {
  metadata_synced: "neutral",
  downloaded: "neutral",
  parsed: "ready",
  xbrl_extracted: "ready",
};

function FilingStatusBadge({ status }: { status: string }) {
  const tone = STATUS_TONE[status] ?? "neutral";
  return <StatusBadge label={status.replace(/_/g, " ")} tone={tone} />;
}

export function FilingMetadataBrowser({ initialCompanyId }: { initialCompanyId?: number }) {
  const [companyIdInput, setCompanyIdInput] = useState(initialCompanyId ? String(initialCompanyId) : "");
  const [companyId, setCompanyId] = useState<number | null>(initialCompanyId ?? null);
  const [selectedFilingId, setSelectedFilingId] = useState<number | null>(null);
  const [formTypeFilter, setFormTypeFilter] = useState("10-K");
  const queryClient = useQueryClient();

  const filingsQuery = useQuery({
    queryKey: ["company-filings", companyId, formTypeFilter],
    queryFn: () =>
      apiClient.listCompanyFilings({
        company_id: companyId ?? 0,
        query: { form_type: formTypeFilter || undefined, limit: 50 },
      }),
    enabled: companyId !== null,
  });

  const sectionsQuery = useQuery({
    queryKey: ["filing-sections", selectedFilingId],
    queryFn: () => apiClient.listFilingSections({ filing_id: selectedFilingId ?? 0 }),
    enabled: selectedFilingId !== null,
  });

  const downloadMutation = useMutation({
    mutationFn: (filingId: number) => apiClient.downloadFiling({ filing_id: filingId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["company-filings", companyId] });
    },
  });

  const parseMutation = useMutation({
    mutationFn: (filingId: number) => apiClient.parseFiling({ filing_id: filingId }),
    onSuccess: (_data, filingId) => {
      queryClient.invalidateQueries({ queryKey: ["company-filings", companyId] });
      setSelectedFilingId(filingId);
    },
  });

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = Number.parseInt(companyIdInput, 10);
    setCompanyId(Number.isFinite(parsed) && parsed > 0 ? parsed : null);
    setSelectedFilingId(null);
  }

  function onFormTypeChange(value: string) {
    setFormTypeFilter(value);
    setSelectedFilingId(null);
  }

  const actionError = downloadMutation.isError || parseMutation.isError;

  return (
    <div>
      <WorkspaceSection
        description="Enter a local company ID after syncing company metadata to browse filing artifacts and parsed sections."
        title="Filing browser"
      >
        <form className="flex flex-col gap-3 sm:flex-row" onSubmit={onSubmit}>
          <input
            className="min-h-10 flex-1 rounded border border-border bg-panel px-3 text-sm outline-none focus:border-slate-500"
            inputMode="numeric"
            onChange={(event) => setCompanyIdInput(event.target.value)}
            placeholder="Company ID"
            value={companyIdInput}
          />
          <select
            className="rounded border border-border bg-panel px-3 py-2 text-sm outline-none focus:border-slate-500"
            onChange={(e) => onFormTypeChange(e.target.value)}
            value={formTypeFilter}
          >
            <option value="">All forms</option>
            <option value="10-K">10-K</option>
            <option value="10-Q">10-Q</option>
            <option value="8-K">8-K</option>
            <option value="DEF 14A">DEF 14A</option>
          </select>
          <button className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white" type="submit">
            Load filings
          </button>
        </form>
      </WorkspaceSection>

      {filingsQuery.isPending && companyId !== null ? <StatusBadge label="Loading filings" tone="pending" /> : null}
      {filingsQuery.isError ? <StatusBadge label="Unable to load filing metadata" tone="error" /> : null}
      {actionError ? <StatusBadge label={downloadMutation.isError ? "Download failed" : "Parse failed"} tone="error" /> : null}

      {filingsQuery.data ? (
        <WorkspaceSection description="Download to store the raw file, then Parse to extract sections and text chunks." title="Filings">
          <div className="overflow-hidden rounded border border-border bg-panel">
            <table className="w-full border-collapse text-left text-sm">
              <thead className="bg-slate-50 text-muted">
                <tr>
                  <th className="border-b border-border px-3 py-2 text-muted">#</th>
                  <th className="border-b border-border px-3 py-2">Form</th>
                  <th className="border-b border-border px-3 py-2">Filed</th>
                  <th className="border-b border-border px-3 py-2">Period</th>
                  <th className="border-b border-border px-3 py-2">Accession</th>
                  <th className="border-b border-border px-3 py-2">Status</th>
                  <th className="border-b border-border px-3 py-2">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filingsQuery.data.data.length === 0 ? (
                  <tr>
                    <td className="px-3 py-4 text-muted" colSpan={6}>
                      No filing metadata is stored for this company.
                    </td>
                  </tr>
                ) : (
                  filingsQuery.data.data.map((filing) => (
                    <tr
                      className={`border-b border-border last:border-b-0 ${selectedFilingId === filing.id ? "bg-slate-50" : ""}`}
                      key={filing.id}
                    >
                      <td className="px-3 py-2 font-mono text-xs text-muted">{filing.id}</td>
                      <td className="px-3 py-2 font-medium">{filing.form_type}</td>
                      <td className="px-3 py-2">{filing.filed_at}</td>
                      <td className="px-3 py-2">{filing.period_end ?? "-"}</td>
                      <td className="px-3 py-2 font-mono text-xs">{filing.accession_number}</td>
                      <td className="px-3 py-2">
                        <FilingStatusBadge status={filing.status} />
                      </td>
                      <td className="flex gap-2 px-3 py-2">
                        {filing.status === "metadata_synced" && (
                          <button
                            className="rounded bg-slate-700 px-3 py-1 text-xs font-medium text-white disabled:opacity-50"
                            disabled={downloadMutation.isPending}
                            onClick={() => downloadMutation.mutate(filing.id)}
                            type="button"
                          >
                            {downloadMutation.isPending && downloadMutation.variables === filing.id
                              ? "Downloading…"
                              : "Download"}
                          </button>
                        )}
                        {filing.status === "downloaded" && (
                          <button
                            className="rounded bg-emerald-700 px-3 py-1 text-xs font-medium text-white disabled:opacity-50"
                            disabled={parseMutation.isPending}
                            onClick={() => parseMutation.mutate(filing.id)}
                            type="button"
                          >
                            {parseMutation.isPending && parseMutation.variables === filing.id
                              ? "Parsing…"
                              : "Parse"}
                          </button>
                        )}
                        {(filing.status === "parsed" || filing.status === "xbrl_extracted") && (
                          <>
                            <button
                              className="rounded bg-slate-200 px-3 py-1 text-xs font-medium text-slate-700"
                              onClick={() =>
                                setSelectedFilingId(
                                  selectedFilingId === filing.id ? null : filing.id
                                )
                              }
                              type="button"
                            >
                              {selectedFilingId === filing.id ? "Hide sections" : "View sections"}
                            </button>
                            <Link
                              className="rounded bg-indigo-600 px-3 py-1 text-xs font-medium text-white"
                              href={`/financials?filing_id=${filing.id}`}
                            >
                              View XBRL
                            </Link>
                          </>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </WorkspaceSection>
      ) : null}

      {selectedFilingId !== null && sectionsQuery.data ? (
        <WorkspaceSection
          description={`${sectionsQuery.data.data.length} sections extracted from filing #${selectedFilingId}.`}
          title="Parsed sections"
        >
          <div className="overflow-hidden rounded border border-border bg-panel">
            <table className="w-full border-collapse text-left text-sm">
              <thead className="bg-slate-50 text-muted">
                <tr>
                  <th className="border-b border-border px-3 py-2">Seq</th>
                  <th className="border-b border-border px-3 py-2">Canonical name</th>
                  <th className="border-b border-border px-3 py-2">Heading</th>
                  <th className="border-b border-border px-3 py-2">Chunks</th>
                </tr>
              </thead>
              <tbody>
                {sectionsQuery.data.data.map((section) => (
                  <tr
                    className={`border-b border-border last:border-b-0 ${section.parent_id !== null ? "pl-6" : ""}`}
                    key={section.id}
                  >
                    <td className="px-3 py-2 text-muted">{section.sequence}</td>
                    <td className="px-3 py-2 font-mono text-xs">{section.canonical_name}</td>
                    <td className={`px-3 py-2 ${section.parent_id === null ? "font-semibold" : "pl-6"}`}>
                      {section.heading}
                    </td>
                    <td className="px-3 py-2 text-muted">{section.chunk_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </WorkspaceSection>
      ) : null}
    </div>
  );
}
