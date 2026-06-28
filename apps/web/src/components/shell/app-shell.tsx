"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { navigationItems, titleForPath } from "@/lib/navigation";

export function AppShell({ children }: Readonly<{ children: React.ReactNode }>) {
  const pathname = usePathname();
  const title = titleForPath(pathname);

  return (
    <div className="min-h-screen bg-background text-foreground">
      <aside className="fixed inset-y-0 left-0 hidden w-64 border-r border-border bg-panel lg:block">
        <div className="border-b border-border px-5 py-5">
          <p className="text-sm font-semibold uppercase tracking-wide text-muted">Equity-AI</p>
          <p className="mt-1 text-lg font-semibold">Research OS</p>
        </div>
        <nav aria-label="Primary navigation" className="px-3 py-4">
          {navigationItems.map((item) => {
            const isActive = item.href === pathname;
            return (
              <Link
                aria-current={isActive ? "page" : undefined}
                className={`block rounded px-3 py-2 text-sm transition ${
                  isActive
                    ? "bg-slate-900 text-white"
                    : "text-slate-700 hover:bg-slate-100 hover:text-slate-950"
                }`}
                href={item.href}
                key={item.href}
              >
                <span className="font-medium">{item.label}</span>
                <span className={`mt-0.5 block text-xs ${isActive ? "text-slate-200" : "text-muted"}`}>
                  {item.description}
                </span>
              </Link>
            );
          })}
        </nav>
      </aside>

      <div className="lg:pl-64">
        <header className="sticky top-0 z-10 border-b border-border bg-panel/95 px-4 py-3 backdrop-blur">
          <div className="mx-auto flex max-w-7xl items-center justify-between gap-4">
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-muted">Research workspace</p>
              <h1 className="text-xl font-semibold">{title}</h1>
            </div>
            <Link className="rounded border border-border px-3 py-2 text-sm font-medium" href="/admin">
              Runtime status
            </Link>
          </div>
        </header>

        <nav aria-label="Mobile navigation" className="border-b border-border bg-panel p-3 lg:hidden">
          <div className="flex gap-2 overflow-x-auto">
            {navigationItems.map((item) => (
              <Link className="shrink-0 rounded border border-border px-3 py-2 text-sm" href={item.href} key={item.href}>
                {item.label}
              </Link>
            ))}
          </div>
        </nav>

        <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
      </div>
    </div>
  );
}

