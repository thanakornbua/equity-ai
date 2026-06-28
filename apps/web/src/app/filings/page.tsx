import { FilingMetadataBrowser } from "@/features/filings/filing-metadata-browser";

export default async function FilingsPage({ searchParams }: { searchParams: Promise<{ company_id?: string }> }) {
  const params = await searchParams;
  const parsed = params.company_id ? Number.parseInt(params.company_id, 10) : undefined;
  const initialCompanyId = Number.isFinite(parsed) && parsed! > 0 ? parsed : undefined;
  return <FilingMetadataBrowser initialCompanyId={initialCompanyId} />;
}
