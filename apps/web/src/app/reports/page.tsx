import { WorkspaceEmptyState } from "@/features/workspace/workspace-empty-state";

export default function ReportsPage() {
  return (
    <WorkspaceEmptyState
      message="Report Studio will use approved facts and citations to produce English and Thai research publications in a later sprint."
      title="Report Studio is waiting for approved evidence"
    />
  );
}

