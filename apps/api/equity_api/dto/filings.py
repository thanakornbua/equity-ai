"""Filing detail, source document, section, and chunk API DTOs."""

from datetime import datetime

from pydantic import BaseModel, Field


class SourceDocumentResponse(BaseModel):
    """Source document artifact response."""

    id: int = Field(description="Internal source document identifier.")
    filing_id: int = Field(description="Filing this document belongs to.")
    document_type: str = Field(description="Document type such as primary or exhibit.")
    path: str = Field(description="Relative path from the data root.")
    sha256: str = Field(description="SHA-256 checksum of the stored file.")
    mime_type: str | None = Field(description="MIME type if known.")
    source_url: str | None = Field(description="URL the document was downloaded from.")
    created_at: datetime = Field(description="When the artifact was stored.")


class FilingDetailResponse(BaseModel):
    """Filing metadata with associated source documents."""

    id: int = Field(description="Internal filing identifier.")
    company_id: int = Field(description="Internal company identifier.")
    accession_number: str = Field(description="SEC accession number.")
    form_type: str = Field(description="SEC form type.")
    filed_at: str = Field(description="Filing date.")
    period_end: str | None = Field(description="Reported period end date.")
    primary_document: str = Field(description="Primary filing document filename.")
    is_amendment: bool = Field(description="Whether this is an amended filing.")
    status: str = Field(description="Local metadata status.")
    source_documents: list[SourceDocumentResponse] = Field(
        description="Downloaded artifact records."
    )


class FilingDownloadResponse(BaseModel):
    """Result of a filing document download request."""

    filing_id: int = Field(description="Internal filing identifier.")
    documents_saved: int = Field(description="Number of new artifact records created.")
    status: str = Field(description="Updated filing status.")


class FilingSectionResponse(BaseModel):
    """One logical section of a parsed filing."""

    id: int = Field(description="Internal section identifier.")
    filing_id: int = Field(description="Filing this section belongs to.")
    parent_id: int | None = Field(description="Parent section identifier if nested.")
    canonical_name: str = Field(description="Stable snake_case section identifier.")
    heading: str = Field(description="Original heading text from the filing.")
    sequence: int = Field(description="Zero-based order within the filing.")
    chunk_count: int = Field(description="Number of text chunks in this section.")


class FilingParseResponse(BaseModel):
    """Result of parsing a filing into sections and chunks."""

    filing_id: int = Field(description="Internal filing identifier.")
    sections_created: int = Field(description="Number of sections persisted.")
    chunks_created: int = Field(description="Number of text chunks persisted.")
    status: str = Field(description="Updated filing status.")
