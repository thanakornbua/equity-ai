"""SQLModel table mappings for SQLite persistence."""

from datetime import datetime

from sqlmodel import Field, SQLModel


class CompanyRecord(SQLModel, table=True):
    """SQLModel mapping for the `companies` table."""

    __tablename__ = "companies"

    id: int | None = Field(default=None, primary_key=True)
    cik: str = Field(index=True, unique=True, nullable=False, min_length=10, max_length=10)
    legal_name: str = Field(nullable=False)
    created_at: datetime = Field(nullable=False)
    updated_at: datetime = Field(nullable=False)


class CompanyAliasRecord(SQLModel, table=True):
    """SQLModel mapping for the `company_aliases` table."""

    __tablename__ = "company_aliases"

    id: int | None = Field(default=None, primary_key=True)
    company_id: int = Field(foreign_key="companies.id", nullable=False, index=True)
    alias: str = Field(nullable=False)
    alias_type: str = Field(nullable=False)
    created_at: datetime = Field(nullable=False)


class SecurityRecord(SQLModel, table=True):
    """SQLModel mapping for the `securities` table."""

    __tablename__ = "securities"

    id: int | None = Field(default=None, primary_key=True)
    company_id: int = Field(foreign_key="companies.id", nullable=False, index=True)
    ticker: str = Field(nullable=False, index=True)
    exchange: str = Field(nullable=False)
    security_type: str = Field(nullable=False)
    active: bool = Field(default=True, nullable=False)
    created_at: datetime = Field(nullable=False)
    updated_at: datetime = Field(nullable=False)


class FilingRecord(SQLModel, table=True):
    """SQLModel mapping for the `filings` table."""

    __tablename__ = "filings"

    id: int | None = Field(default=None, primary_key=True)
    company_id: int = Field(foreign_key="companies.id", nullable=False, index=True)
    accession_number: str = Field(nullable=False)
    form_type: str = Field(nullable=False, index=True)
    filed_at: str = Field(nullable=False, index=True)
    period_end: str | None = Field(default=None)
    primary_document: str = Field(nullable=False)
    is_amendment: bool = Field(default=False, nullable=False)
    status: str = Field(nullable=False)
    created_at: datetime = Field(nullable=False)
    updated_at: datetime = Field(nullable=False)


class SourceDocumentRecord(SQLModel, table=True):
    """SQLModel mapping for the `source_documents` table."""

    __tablename__ = "source_documents"

    id: int | None = Field(default=None, primary_key=True)
    filing_id: int = Field(foreign_key="filings.id", nullable=False, index=True)
    document_type: str = Field(nullable=False)
    path: str = Field(nullable=False)
    sha256: str = Field(nullable=False)
    mime_type: str | None = Field(default=None)
    source_url: str | None = Field(default=None)
    created_at: datetime = Field(nullable=False)


class FilingSectionRecord(SQLModel, table=True):
    """SQLModel mapping for the `filing_sections` table."""

    __tablename__ = "filing_sections"

    id: int | None = Field(default=None, primary_key=True)
    filing_id: int = Field(foreign_key="filings.id", nullable=False, index=True)
    parent_id: int | None = Field(default=None, foreign_key="filing_sections.id", index=True)
    canonical_name: str | None = Field(default=None)
    heading: str = Field(nullable=False)
    sequence: int = Field(nullable=False)
    source_location: str | None = Field(default=None)
    created_at: datetime = Field(nullable=False)


class SourceChunkRecord(SQLModel, table=True):
    """SQLModel mapping for the `source_chunks` table."""

    __tablename__ = "source_chunks"

    id: int | None = Field(default=None, primary_key=True)
    section_id: int = Field(foreign_key="filing_sections.id", nullable=False, index=True)
    chunk_index: int = Field(nullable=False)
    text: str = Field(nullable=False)
    token_count: int = Field(default=0, nullable=False)
    source_location: str | None = Field(default=None)
    created_at: datetime = Field(nullable=False)


class XbrlFactRecord(SQLModel, table=True):
    """SQLModel mapping for the `xbrl_facts` table."""

    __tablename__ = "xbrl_facts"

    id: int | None = Field(default=None, primary_key=True)
    filing_id: int = Field(foreign_key="filings.id", nullable=False, index=True)
    taxonomy: str = Field(nullable=False)
    concept: str = Field(nullable=False)
    label: str | None = Field(default=None)
    unit: str = Field(nullable=False)
    value: str = Field(nullable=False)
    numeric_value: float | None = Field(default=None)
    period_start: str | None = Field(default=None)
    period_end: str = Field(nullable=False)
    fiscal_year: int | None = Field(default=None)
    fiscal_period: str | None = Field(default=None)
    frame: str | None = Field(default=None)
    created_at: datetime = Field(nullable=False)
