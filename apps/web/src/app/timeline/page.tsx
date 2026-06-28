import { WorkspaceEmptyState } from "@/features/workspace/workspace-empty-state";

export default function TimelinePage() {
  return (
    <WorkspaceEmptyState
      message="Material events, filing dates, management changes, and analyst notes will appear after timeline extraction is enabled."
      title="Timeline has no events yet"
    />
  );
}

