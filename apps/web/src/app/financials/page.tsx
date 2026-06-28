import { XbrlFactsBrowser } from "@/features/financials/xbrl-facts-browser";

export default async function FinancialsPage({ searchParams }: { searchParams: Promise<{ filing_id?: string }> }) {
  const params = await searchParams;
  const parsed = params.filing_id ? Number.parseInt(params.filing_id, 10) : undefined;
  const initialFilingId = Number.isFinite(parsed) && parsed! > 0 ? parsed : undefined;
  return <XbrlFactsBrowser initialFilingId={initialFilingId} />;
}
