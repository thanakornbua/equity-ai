"""Company and SEC filing metadata endpoints."""

from typing import Annotated

from equity_domain.companies.models import Company, Security
from equity_domain.filings.models import Filing
from fastapi import APIRouter, Depends, Query, Request

from equity_api.dependencies.services import get_company_metadata_service
from equity_api.dto.companies import (
    CompanyResponse,
    CompanySearchResponse,
    CompanySyncRequest,
    CompanySyncResponse,
    FilingResponse,
    SecCompanyMatchResponse,
    SecurityResponse,
)
from equity_api.dto.envelope import ApiEnvelope, ResponseMeta
from equity_api.services.companies import CompanyMetadataService

router = APIRouter(prefix="/companies", tags=["companies"])
CompanyServiceDependency = Annotated[CompanyMetadataService, Depends(get_company_metadata_service)]


@router.get(
    "",
    operation_id="search_companies",
    summary="Search local and SEC company metadata",
    response_model=ApiEnvelope[CompanySearchResponse],
)
def search_companies(
    request: Request,
    service: CompanyServiceDependency,
    q: str = "",
) -> ApiEnvelope[CompanySearchResponse]:
    """Search locally persisted companies and SEC ticker metadata."""

    if q.strip():
        result = service.search_companies(q)
        local = result.local
        sec_matches = result.sec_matches
    else:
        local = service.list_local_companies()
        sec_matches = []
    return ApiEnvelope(
        data=CompanySearchResponse(
            local=[company_response(company, []) for company in local],
            sec_matches=[
                SecCompanyMatchResponse(
                    cik=match.cik,
                    legal_name=match.legal_name,
                    ticker=match.ticker,
                    exchange=match.exchange,
                )
                for match in sec_matches
            ],
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.post(
    "/sync",
    operation_id="sync_company_metadata",
    summary="Sync SEC company submissions metadata",
    response_model=ApiEnvelope[CompanySyncResponse],
)
def sync_company_metadata(
    request: Request,
    payload: CompanySyncRequest,
    service: CompanyServiceDependency,
) -> ApiEnvelope[CompanySyncResponse]:
    """Sync SEC company identity and recent filing metadata."""

    result = service.sync_company(payload.query)
    return ApiEnvelope(
        data=CompanySyncResponse(
            company=company_response(result.company, result.securities),
            filings_synced=result.filings_synced,
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.get(
    "/{company_id}",
    operation_id="get_company",
    summary="Get local company identity",
    response_model=ApiEnvelope[CompanyResponse],
)
def get_company(
    request: Request,
    company_id: int,
    service: CompanyServiceDependency,
) -> ApiEnvelope[CompanyResponse]:
    """Return a locally persisted company identity."""

    company, securities = service.get_company(company_id)
    return ApiEnvelope(
        data=company_response(company, securities),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.get(
    "/{company_id}/filings",
    operation_id="list_company_filings",
    summary="List local SEC filing metadata for a company",
    response_model=ApiEnvelope[list[FilingResponse]],
)
def list_company_filings(
    request: Request,
    company_id: int,
    service: CompanyServiceDependency,
    form_type: str | None = Query(default=None, description="Filter by form type, e.g. 10-K or 10-Q."),
    limit: int = Query(default=50, ge=1, le=500, description="Maximum number of filings to return."),
) -> ApiEnvelope[list[FilingResponse]]:
    """Return locally stored filing metadata for a company."""

    filings = service.list_filings(company_id)
    if form_type:
        filings = [f for f in filings if f.form_type == form_type.upper()]
    return ApiEnvelope(
        data=[filing_response(filing) for filing in filings[:limit]],
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


def company_response(company: Company, securities: list[Security]) -> CompanyResponse:
    """Map a company domain object to an API response."""

    return CompanyResponse(
        id=int(company.id),
        cik=company.cik,
        legal_name=company.legal_name,
        securities=[
            SecurityResponse(
                ticker=security.ticker,
                exchange=security.exchange,
                security_type=security.security_type,
                active=security.active,
            )
            for security in securities
        ],
    )


def filing_response(filing: Filing) -> FilingResponse:
    """Map a filing domain object to an API response."""

    return FilingResponse(
        id=filing.id,
        company_id=int(filing.company_id),
        accession_number=filing.accession_number,
        form_type=filing.form_type,
        filed_at=filing.filed_at,
        period_end=filing.period_end,
        primary_document=filing.primary_document,
        is_amendment=filing.is_amendment,
        status=filing.status,
    )
