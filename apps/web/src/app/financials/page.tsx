import { WorkspaceEmptyState } from "@/features/workspace/workspace-empty-state";

export default function FinancialsPage() {
  return (
    <WorkspaceEmptyState
      message="Financial statement tables and metrics will be populated from normalized XBRL facts in the financial pipeline sprints."
      title="Financial workbench is ready for normalized data"
    />
  );
}

