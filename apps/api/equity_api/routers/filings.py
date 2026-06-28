"""Filing detail, artifact download, parse, and section endpoints."""

from typing import Annotated

from equity_domain.filings.models import Filing, FilingSection, SourceDocument
from fastapi import APIRouter, Depends, Request

from equity_api.dependencies.services import get_filing_download_service
from equity_api.dto.envelope import ApiEnvelope, ResponseMeta
from equity_api.dto.filings import (
    FilingDetailResponse,
    FilingDownloadResponse,
    FilingParseResponse,
    FilingSectionResponse,
    SourceDocumentResponse,
)
from equity_api.services.filings import FilingDownloadService  # noqa: F401 used as DI type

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


@router.post(
    "/{filing_id}/parse",
    operation_id="parse_filing",
    summary="Parse filing HTML into sections and text chunks",
    response_model=ApiEnvelope[FilingParseResponse],
)
def parse_filing(
    request: Request,
    filing_id: int,
    service: FilingServiceDependency,
) -> ApiEnvelope[FilingParseResponse]:
    """Parse the downloaded primary document into structured sections and retrieval chunks."""

    result = service.parse_filing(filing_id)
    return ApiEnvelope(
        data=FilingParseResponse(
            filing_id=result.filing_id,
            sections_created=result.sections_created,
            chunks_created=result.chunks_created,
            status=result.status,
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.get(
    "/{filing_id}/sections",
    operation_id="list_filing_sections",
    summary="List parsed sections for a filing",
    response_model=ApiEnvelope[list[FilingSectionResponse]],
)
def list_filing_sections(
    request: Request,
    filing_id: int,
    service: FilingServiceDependency,
) -> ApiEnvelope[list[FilingSectionResponse]]:
    """Return the structured sections extracted from a parsed filing."""

    section_pairs = service.get_filing_sections(filing_id)
    return ApiEnvelope(
        data=[filing_section_response(section, chunk_count) for section, chunk_count in section_pairs],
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


def filing_section_response(section: FilingSection, chunk_count: int) -> FilingSectionResponse:
    """Map a domain filing section to an API response."""

    return FilingSectionResponse(
        id=section.id,
        filing_id=section.filing_id,
        parent_id=section.parent_id,
        canonical_name=section.canonical_name,
        heading=section.heading,
        sequence=section.sequence,
        chunk_count=chunk_count,
    )
