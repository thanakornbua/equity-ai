"""Filing detail and artifact download endpoints."""

from typing import Annotated

from equity_domain.filings.models import Filing, SourceDocument
from fastapi import APIRouter, Depends, Request

from equity_api.dependencies.services import get_filing_download_service
from equity_api.dto.envelope import ApiEnvelope, ResponseMeta
from equity_api.dto.filings import FilingDetailResponse, FilingDownloadResponse, SourceDocumentResponse
from equity_api.services.filings import FilingDownloadService

router = APIRouter(prefix="/filings", tags=["filings"])
FilingServiceDependency = Annotated[FilingDownloadService, Depends(get_filing_download_service)]


@router.get(
    "/{filing_id}",
    operation_id="get_filing",
    summary="Get filing detail with source documents",
    response_model=ApiEnvelope[FilingDetailResponse],
)
def get_filing(
    request: Request,
    filing_id: int,
    service: FilingServiceDependency,
) -> ApiEnvelope[FilingDetailResponse]:
    """Return a locally stored filing and its downloaded artifacts."""

    filing, docs = service.get_filing_with_documents(filing_id)
    return ApiEnvelope(
        data=filing_detail_response(filing, docs),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.post(
    "/{filing_id}/download",
    operation_id="download_filing",
    summary="Download and store the primary filing document",
    response_model=ApiEnvelope[FilingDownloadResponse],
)
def download_filing(
    request: Request,
    filing_id: int,
    service: FilingServiceDependency,
) -> ApiEnvelope[FilingDownloadResponse]:
    """Download the primary document for a filing and persist it as a local artifact."""

    result = service.download_primary_document(filing_id)
    return ApiEnvelope(
        data=FilingDownloadResponse(
            filing_id=result.filing_id,
            documents_saved=result.documents_saved,
            status=result.status,
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


def source_document_response(doc: SourceDocument) -> SourceDocumentResponse:
    """Map a domain source document to an API response."""

    return SourceDocumentResponse(
        id=doc.id,
        filing_id=doc.filing_id,
        document_type=doc.document_type,
        path=str(doc.path),
        sha256=doc.sha256,
        mime_type=doc.mime_type,
        source_url=doc.source_url,
        created_at=doc.created_at,
    )


def filing_detail_response(filing: Filing, docs: list[SourceDocument]) -> FilingDetailResponse:
    """Map a domain filing and its documents to an API detail response."""

    return FilingDetailResponse(
        id=filing.id,
        company_id=int(filing.company_id),
        accession_number=filing.accession_number,
        form_type=filing.form_type,
        filed_at=filing.filed_at.isoformat(),
        period_end=filing.period_end.isoformat() if filing.period_end else None,
        primary_document=filing.primary_document,
        is_amendment=filing.is_amendment,
        status=filing.status,
        source_documents=[source_document_response(doc) for doc in docs],
    )
