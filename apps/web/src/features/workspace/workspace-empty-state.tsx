import Link from "next/link";

interface WorkspaceEmptyStateProps {
  title: string;
  message: string;
  actionHref?: string;
  actionLabel?: string;
}

export function WorkspaceEmptyState({
  title,
  message,
  actionHref,
  actionLabel
}: WorkspaceEmptyStateProps) {
  return (
    <div className="rounded border border-dashed border-border bg-panel px-4 py-8 text-center">
      <h2 className="text-base font-semibold">{title}</h2>
      <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-muted">{message}</p>
      {actionHref && actionLabel ? (
        <Link
          className="mt-4 inline-flex rounded bg-slate-900 px-3 py-2 text-sm font-medium text-white"
          href={actionHref}
        >
          {actionLabel}
        </Link>
      ) : null}
    </div>
  );
}
