import { WorkspaceEmptyState } from "@/features/workspace/workspace-empty-state";

export default function KnowledgePage() {
  return (
    <WorkspaceEmptyState
      message="Facts, citations, conflicts, and semantic search results will appear after filing parsing and knowledge extraction pipelines run."
      title="Knowledge base has no selected company context"
    />
  );
}

