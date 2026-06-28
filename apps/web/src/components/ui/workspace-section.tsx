interface WorkspaceSectionProps {
  title: string;
  description: string;
  children?: React.ReactNode;
}

export function WorkspaceSection({ title, description, children }: WorkspaceSectionProps) {
  return (
    <section className="border-b border-border py-6 last:border-b-0">
      <div className="grid gap-4 md:grid-cols-[240px_1fr]">
        <div>
          <h2 className="text-base font-semibold">{title}</h2>
          <p className="mt-1 text-sm leading-6 text-muted">{description}</p>
        </div>
        <div>{children}</div>
      </div>
    </section>
  );
}

