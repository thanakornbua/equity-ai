"""Unit tests for company API route mapping."""

from datetime import UTC, date, datetime

from equity_domain.companies.models import Company, CompanyId, Security
from equity_domain.filings.models import Filing
from fastapi import Request

from equity_api.dto.companies import CompanySyncRequest
from equity_api.routers.companies import list_company_filings, sync_company_metadata
from equity_api.services.companies import CompanySyncResult


def request_with_trace_id(trace_id: str) -> Request:
    """Create a minimal request object with trace state."""

    request = Request({"type": "http", "method": "GET", "path": "/", "headers": []})
    request.state.trace_id = trace_id
    return request


class FakeCompanyService:
    """Company service fake for route tests."""

    def sync_company(self, query: str) -> CompanySyncResult:
        """Return deterministic sync result."""

        now = datetime.now(tz=UTC)
        company = Company(
            id=CompanyId(1),
            cik="0000320193",
            legal_name="Apple Inc.",
            created_at=now,
            updated_at=now,
        )
        return CompanySyncResult(
            company=company,
            securities=[
                Security(
                    id=1,
                    company_id=company.id,
                    ticker="AAPL",
                    exchange="NASDAQ",
                    security_type="common_stock",
                    active=True,
                    created_at=now,
                    updated_at=now,
                )
            ],
            filings_synced=1,
        )

    def list_filings(self, company_id: int) -> list[Filing]:
        """Return deterministic filing metadata."""

        now = datetime.now(tz=UTC)
        return [
            Filing(
                id=1,
                company_id=CompanyId(company_id),
                accession_number="0000320193-24-000123",
                form_type="10-K",
                filed_at=date(2024, 11, 1),
                period_end=date(2024, 9, 28),
                primary_document="aapl-20240928.htm",
                is_amendment=False,
                status="metadata_synced",
                created_at=now,
                updated_at=now,
            )
        ]


def test_sync_company_route_returns_enveloped_response() -> None:
    """Sync route maps service output into the API envelope."""

    response = sync_company_metadata(
        request_with_trace_id("trace-sync"),
        CompanySyncRequest(query="AAPL"),
        FakeCompanyService(),
    )

    assert response.meta.trace_id == "trace-sync"
    assert response.data.company.cik == "0000320193"
    assert response.data.filings_synced == 1


def test_list_company_filings_route_returns_metadata() -> None:
    """Filing route maps metadata into response DTOs."""

    response = list_company_filings(
        request_with_trace_id("trace-filings"),
        1,
        FakeCompanyService(),
        form_type=None,
        limit=50,
    )

    assert response.meta.trace_id == "trace-filings"
    assert response.data[0].form_type == "10-K"
