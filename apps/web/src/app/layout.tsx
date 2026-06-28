import type { Metadata } from "next";

import { AppShell } from "@/components/shell/app-shell";
import { Providers } from "@/components/shell/providers";

import "./globals.css";

export const metadata: Metadata = {
  title: "Equity-AI",
  description: "Local-first investment research operating system"
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <AppShell>{children}</AppShell>
        </Providers>
      </body>
    </html>
  );
}
