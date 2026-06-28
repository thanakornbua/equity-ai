"""XBRL financial fact extraction and query endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request

from equity_api.dependencies.services import get_xbrl_extraction_service
from equity_api.dto.envelope import ApiEnvelope, ResponseMeta
from equity_api.dto.xbrl import XbrlExtractResponse, XbrlFactResponse
from equity_api.services.xbrl import XbrlExtractionService

router = APIRouter(prefix="/filings", tags=["xbrl"])
XbrlServiceDependency = Annotated[XbrlExtractionService, Depends(get_xbrl_extraction_service)]


@router.post(
    "/{filing_id}/extract-xbrl",
    operation_id="extract_xbrl_facts",
    summary="Fetch and store XBRL financial facts for a filing",
    response_model=ApiEnvelope[XbrlExtractResponse],
)
def extract_xbrl_facts(
    request: Request,
    filing_id: int,
    service: XbrlServiceDependency,
) -> ApiEnvelope[XbrlExtractResponse]:
    """Download all XBRL facts for the filing's company, filter to this accession, and persist."""

    result = service.extract_xbrl_facts(filing_id)
    return ApiEnvelope(
        data=XbrlExtractResponse(
            filing_id=result.filing_id,
            facts_created=result.facts_created,
            status=result.status,
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.get(
    "/{filing_id}/xbrl-facts",
    operation_id="list_xbrl_facts",
    summary="List stored XBRL facts for a filing",
    response_model=ApiEnvelope[list[XbrlFactResponse]],
)
def list_xbrl_facts(
    request: Request,
    filing_id: int,
    service: XbrlServiceDependency,
    taxonomy: str | None = Query(default=None, description="Filter by taxonomy (us-gaap, dei)."),
    concept: str | None = Query(default=None, description="Filter by concept name substring."),
    limit: int = Query(default=200, ge=1, le=1000, description="Maximum number of facts to return."),
) -> ApiEnvelope[list[XbrlFactResponse]]:
    """Return stored XBRL facts for a filing with optional taxonomy and concept filters."""

    facts = service.list_xbrl_facts(filing_id=filing_id, taxonomy=taxonomy, concept=concept, limit=limit)
    return ApiEnvelope(
        data=[_fact_response(f) for f in facts],
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


def _fact_response(fact) -> XbrlFactResponse:
    return XbrlFactResponse(
        id=fact.id,
        filing_id=fact.filing_id,
        taxonomy=fact.taxonomy,
        concept=fact.concept,
        label=fact.label,
        unit=fact.unit,
        value=fact.value,
        numeric_value=fact.numeric_value,
        period_start=fact.period_start.isoformat() if fact.period_start else None,
        period_end=fact.period_end.isoformat(),
        fiscal_year=fact.fiscal_year,
        fiscal_period=fact.fiscal_period,
        frame=fact.frame,
    )
