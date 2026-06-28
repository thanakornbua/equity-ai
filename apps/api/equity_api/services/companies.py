"""Company metadata application service."""

from dataclasses import dataclass
from http import HTTPStatus

from equity_domain.companies.models import Company, CompanyId, CompanyInput, Security, normalize_cik
from equity_domain.filings.models import Filing, FilingInput
from equity_infra.sqlite import SQLiteUnitOfWork

from equity_api.errors import ApiException
from equity_sec import SecCompanyMatch, SecMetadataClient


@dataclass(frozen=True, slots=True)
class CompanySearchResult:
    """Combined local and SEC company search result."""

    local: list[Company]
    sec_matches: list[SecCompanyMatch]


@dataclass(frozen=True, slots=True)
class CompanySyncResult:
    """Result of syncing SEC company submissions metadata."""

    company: Company
    securities: list[Security]
    filings_synced: int


class CompanyMetadataService:
    """Application service for company lookup and SEC metadata synchronization."""

    def __init__(self, unit_of_work: SQLiteUnitOfWork, sec_client: SecMetadataClient) -> None:
        """Create the service from persistence and SEC metadata dependencies."""

        self.unit_of_work = unit_of_work
        self.sec_client = sec_client

    def search_companies(self, query: str) -> CompanySearchResult:
        """Search local companies and SEC ticker metadata."""

        with self.unit_of_work as unit_of_work:
            local = unit_of_work.companies.search(query)
        return CompanySearchResult(
            local=local,
            sec_matches=self.sec_client.search_companies(query),
        )

    def list_local_companies(self) -> list[Company]:
        """Return locally persisted companies."""

        with self.unit_of_work as unit_of_work:
            return unit_of_work.companies.list()

    def get_company(self, company_id: int) -> tuple[Company, list[Security]]:
        """Return a company and securities or raise a structured not-found error."""

        with self.unit_of_work as unit_of_work:
            company = unit_of_work.companies.get_by_id(CompanyId(company_id))
            if company is None:
                raise ApiException(
                    code="company.not_found",
                    message="Company was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"company_id": company_id},
                )
            securities = unit_of_work.companies.list_securities(company.id)
            return company, securities

    def sync_company(self, query: str) -> CompanySyncResult:
        """Sync SEC company identity and recent filing metadata."""

        match = self._resolve_company_match(query)
        submissions = self.sec_client.get_company_submissions(match.cik)
        with self.unit_of_work as unit_of_work:
            company = unit_of_work.companies.get_by_cik(submissions.cik)
            if company is None:
                company = unit_of_work.companies.add(
                    CompanyInput(cik=submissions.cik, legal_name=submissions.legal_name)
                )
            existing_securities = unit_of_work.companies.list_securities(company.id)
            if not any(security.ticker == match.ticker for security in existing_securities):
                unit_of_work.companies.add_security(
                    company.id,
                    match.ticker,
                    match.exchange,
                    "common_stock",
                    True,
                )
            filings_synced = 0
            for filing in submissions.filings:
                unit_of_work.filings.upsert(
                    FilingInput(
                        company_id=company.id,
                        accession_number=filing.accession_number,
                        form_type=filing.form_type,
                        filed_at=filing.filed_at,
                        period_end=filing.period_end,
                        primary_document=filing.primary_document,
                    )
                )
                filings_synced += 1
            securities = unit_of_work.companies.list_securities(company.id)
            return CompanySyncResult(
                company=company,
                securities=securities,
                filings_synced=filings_synced,
            )

    def list_filings(self, company_id: int) -> list[Filing]:
        """Return filing metadata for a company."""

        with self.unit_of_work as unit_of_work:
            company = unit_of_work.companies.get_by_id(CompanyId(company_id))
            if company is None:
                raise ApiException(
                    code="company.not_found",
                    message="Company was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"company_id": company_id},
                )
            return unit_of_work.filings.list_for_company(company.id)

    def _resolve_company_match(self, query: str) -> SecCompanyMatch:
        """Resolve a user query to one SEC company match."""

        normalized_query = query.strip()
        matches = self.sec_client.search_companies(normalized_query)
        if not matches:
            raise ApiException(
                code="sec.company_not_found",
                message="No SEC company matched the query.",
                status_code=HTTPStatus.NOT_FOUND,
                detail={"query": query},
            )
        if normalized_query.isdigit():
            cik = normalize_cik(normalized_query)
            exact_cik_match = next((match for match in matches if match.cik == cik), None)
            if exact_cik_match:
                return exact_cik_match
        exact_ticker_match = next(
            (match for match in matches if match.ticker == normalized_query.upper()),
            None,
        )
        return exact_ticker_match or matches[0]
