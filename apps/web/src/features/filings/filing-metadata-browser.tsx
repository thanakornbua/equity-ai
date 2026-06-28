"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FormEvent, useState } from "react";

import { StatusBadge } from "@/components/ui/status-badge";
import { WorkspaceSection } from "@/components/ui/workspace-section";
import { createApiClient } from "@/lib/api";

const apiClient = createApiClient();

const STATUS_TONE: Record<string, "ready" | "pending" | "error" | "neutral"> = {
  metadata_synced: "neutral",
  downloaded: "ready",
};

function FilingStatusBadge({ status }: { status: string }) {
  const tone = STATUS_TONE[status] ?? "neutral";
  return <StatusBadge label={status.replace(/_/g, " ")} tone={tone} />;
}

export function FilingMetadataBrowser() {
  const [companyIdInput, setCompanyIdInput] = useState("");
  const [companyId, setCompanyId] = useState<number | null>(null);
  const queryClient = useQueryClient();

  const filingsQuery = useQuery({
    queryKey: ["company-filings", companyId],
    queryFn: () => apiClient.listCompanyFilings({ company_id: companyId ?? 0 }),
    enabled: companyId !== null,
  });

  const downloadMutation = useMutation({
    mutationFn: (filingId: number) =>
      apiClient.downloadFiling({ filing_id: filingId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["company-filings", companyId] });
    },
  });

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const parsed = Number.parseInt(companyIdInput, 10);
    setCompanyId(Number.isFinite(parsed) && parsed > 0 ? parsed : null);
  }

  return (
    <div>
      <WorkspaceSection
        description="Enter a local company ID after syncing company metadata to browse filing artifacts."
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
          <button className="rounded bg-slate-900 px-4 py-2 text-sm font-medium text-white" type="submit">
            Load filings
          </button>
        </form>
      </WorkspaceSection>

      {filingsQuery.isPending && companyId !== null ? <StatusBadge label="Loading filings" tone="pending" /> : null}
      {filingsQuery.isError ? <StatusBadge label="Unable to load filing metadata" tone="error" /> : null}

      {downloadMutation.isError ? (
        <StatusBadge label="Download failed" tone="error" />
      ) : null}

      {filingsQuery.data ? (
        <WorkspaceSection description="Metadata synced from SEC submissions. Use Download to store raw filing artifacts locally." title="Filings">
          <div className="overflow-hidden rounded border border-border bg-panel">
            <table className="w-full border-collapse text-left text-sm">
              <thead className="bg-slate-50 text-muted">
                <tr>
                  <th className="border-b border-border px-3 py-2">Form</th>
                  <th className="border-b border-border px-3 py-2">Filed</th>
                  <th className="border-b border-border px-3 py-2">Period</th>
                  <th className="border-b border-border px-3 py-2">Accession</th>
                  <th className="border-b border-border px-3 py-2">Status</th>
                  <th className="border-b border-border px-3 py-2">Action</th>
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
                    <tr className="border-b border-border last:border-b-0" key={filing.id}>
                      <td className="px-3 py-2 font-medium">{filing.form_type}</td>
                      <td className="px-3 py-2">{filing.filed_at}</td>
                      <td className="px-3 py-2">{filing.period_end ?? "-"}</td>
                      <td className="px-3 py-2 font-mono text-xs">{filing.accession_number}</td>
                      <td className="px-3 py-2">
                        <FilingStatusBadge status={filing.status} />
                      </td>
                      <td className="px-3 py-2">
                        {filing.status === "metadata_synced" ? (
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
                        ) : (
                          <span className="text-xs text-muted">{filing.primary_document}</span>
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
    </div>
  );
}
