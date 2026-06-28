"use client";

import { StatusBadge } from "@/components/ui/status-badge";
import { WorkspaceSection } from "@/components/ui/workspace-section";
import { apiBaseUrl } from "@/lib/api";

import { useAdminStatus } from "./use-admin-status";

export function AdminConsole() {
  const query = useAdminStatus();

  if (query.isPending) {
    return <StatusPanel message="Loading runtime status" tone="pending" />;
  }

  if (query.isError) {
    return <StatusPanel message="Unable to load API runtime status" tone="error" />;
  }

  const { health, config, database, models } = query.data;

  return (
    <div>
      <div className="mb-4 flex flex-wrap gap-2">
        <StatusBadge label={health.data.status} tone="ready" />
        <StatusBadge label={models.data.provider} tone={models.data.configured ? "ready" : "neutral"} />
      </div>

      <WorkspaceSection
        description="The frontend reads diagnostics through the FastAPI admin endpoints."
        title="Runtime"
      >
        <DefinitionGrid
          items={[
            ["API base URL", apiBaseUrl],
            ["Environment", health.data.environment],
            ["Data root", health.data.data_root],
            ["Storage writable", String(health.data.storage_ready)],
            ["Trace ID", health.meta.trace_id]
          ]}
        />
      </WorkspaceSection>

      <WorkspaceSection description="SQLite migration state reported by the API." title="Database">
        <DefinitionGrid
          items={[
            ["Path", database.data.path],
            ["Current version", database.data.current_version ?? "not migrated"],
            ["Migrations path", database.data.migrations_path],
            ["Applied versions", database.data.applied_versions.join(", ") || "none"]
          ]}
        />
      </WorkspaceSection>

      <WorkspaceSection description="Provider configuration without contacting model runtimes." title="Models">
        <DefinitionGrid
          items={[
            ["Provider", models.data.provider],
            ["Configured", String(models.data.configured)],
            ["Details", JSON.stringify(models.data.details)]
          ]}
        />
      </WorkspaceSection>

      <WorkspaceSection description="Sanitized values exposed by the backend." title="Configuration">
        <DefinitionGrid
          items={Object.entries(config.data.values).map(([key, value]) => [key, String(value)])}
        />
      </WorkspaceSection>
    </div>
  );
}

function StatusPanel({ message, tone }: { message: string; tone: "pending" | "error" }) {
  return (
    <div className="rounded border border-border bg-panel p-5">
      <StatusBadge label={message} tone={tone} />
    </div>
  );
}

function DefinitionGrid({ items }: { items: Array<[string, string]> }) {
  return (
    <dl className="grid gap-2 text-sm md:grid-cols-2">
      {items.map(([label, value]) => (
        <div className="rounded border border-border bg-panel p-3" key={label}>
          <dt className="font-medium text-muted">{label}</dt>
          <dd className="mt-1 break-words font-mono text-xs text-slate-900">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

