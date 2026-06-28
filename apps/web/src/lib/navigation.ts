export interface NavigationItem {
  href: string;
  label: string;
  description: string;
}

export const navigationItems: NavigationItem[] = [
  {
    href: "/",
    label: "Workspace",
    description: "Company research overview"
  },
  {
    href: "/companies",
    label: "Companies",
    description: "Issuer identity and watchlist entry point"
  },
  {
    href: "/filings",
    label: "Filings",
    description: "SEC filing browser shell"
  },
  {
    href: "/knowledge",
    label: "Knowledge",
    description: "Facts, citations, and retrieval shell"
  },
  {
    href: "/financials",
    label: "Financials",
    description: "Statement and metric workspace shell"
  },
  {
    href: "/timeline",
    label: "Timeline",
    description: "Material event timeline shell"
  },
  {
    href: "/reports",
    label: "Reports",
    description: "English and Thai publishing shell"
  },
  {
    href: "/admin",
    label: "Admin",
    description: "Runtime and configuration diagnostics"
  }
];

export function titleForPath(pathname: string): string {
  const exactMatch = navigationItems.find((item) => item.href === pathname);
  return exactMatch?.label ?? "Equity-AI";
}

