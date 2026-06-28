"""Domain models for SEC filing metadata."""

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from equity_domain.companies.models import CompanyId


@dataclass(frozen=True, slots=True)
class FilingInput:
    """Input required to persist SEC filing metadata."""

    company_id: CompanyId
    accession_number: str
    form_type: str
    filed_at: date
    period_end: date | None
    primary_document: str

    def __post_init__(self) -> None:
        """Validate normalized filing metadata fields."""

        accession_number = self.accession_number.strip()
        form_type = self.form_type.strip().upper()
        primary_document = self.primary_document.strip()
        if not accession_number:
            raise ValueError("accession number must not be empty")
        if not form_type:
            raise ValueError("form type must not be empty")
        if not primary_document:
            raise ValueError("primary document must not be empty")
        object.__setattr__(self, "accession_number", accession_number)
        object.__setattr__(self, "form_type", form_type)
        object.__setattr__(self, "primary_document", primary_document)

    @property
    def is_amendment(self) -> bool:
        """Return whether this filing form is an amendment."""

        return self.form_type.endswith("/A")


@dataclass(frozen=True, slots=True)
class Filing:
    """Persisted SEC filing metadata."""

    id: int
    company_id: CompanyId
    accession_number: str
    form_type: str
    filed_at: date
    period_end: date | None
    primary_document: str
    is_amendment: bool
    status: str
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True, slots=True)
class SourceDocumentInput:
    """Input required to persist a raw filing artifact record."""

    filing_id: int
    document_type: str
    path: Path
    sha256: str
    mime_type: str | None = None
    source_url: str | None = None

    def __post_init__(self) -> None:
        """Validate source document fields."""

        if not self.document_type.strip():
            raise ValueError("document_type must not be empty")
        if not self.sha256.strip():
            raise ValueError("sha256 must not be empty")


@dataclass(frozen=True, slots=True)
class SourceDocument:
    """Persisted raw filing artifact record."""

    id: int
    filing_id: int
    document_type: str
    path: Path
    sha256: str
    mime_type: str | None
    source_url: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class FilingSectionInput:
    """Input required to persist one logical section of a filing."""

    filing_id: int
    canonical_name: str
    heading: str
    sequence: int
    parent_id: int | None = None
    source_location: str | None = None

    def __post_init__(self) -> None:
        """Validate section fields."""

        if not self.canonical_name.strip():
            raise ValueError("canonical_name must not be empty")
        if not self.heading.strip():
            raise ValueError("heading must not be empty")
        if self.sequence < 0:
            raise ValueError("sequence must be non-negative")


@dataclass(frozen=True, slots=True)
class FilingSection:
    """Persisted logical section of a SEC filing."""

    id: int
    filing_id: int
    parent_id: int | None
    canonical_name: str
    heading: str
    sequence: int
    source_location: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class SourceChunkInput:
    """Input required to persist one retrieval-sized text chunk."""

    section_id: int
    chunk_index: int
    text: str
    token_count: int
    source_location: str | None = None

    def __post_init__(self) -> None:
        """Validate chunk fields."""

        if self.chunk_index < 0:
            raise ValueError("chunk_index must be non-negative")
        if self.token_count < 0:
            raise ValueError("token_count must be non-negative")


@dataclass(frozen=True, slots=True)
class SourceChunk:
    """Persisted retrieval-sized text segment from a filing section."""

    id: int
    section_id: int
    chunk_index: int
    text: str
    token_count: int
    source_location: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class XbrlFactInput:
    """Input required to persist one XBRL fact from a filing."""

    filing_id: int
    taxonomy: str
    concept: str
    unit: str
    value: str
    period_end: date
    label: str | None = None
    numeric_value: float | None = None
    period_start: date | None = None
    fiscal_year: int | None = None
    fiscal_period: str | None = None
    frame: str | None = None


@dataclass(frozen=True, slots=True)
class XbrlFact:
    """Persisted XBRL financial fact from a SEC filing."""

    id: int
    filing_id: int
    taxonomy: str
    concept: str
    label: str | None
    unit: str
    value: str
    numeric_value: float | None
    period_start: date | None
    period_end: date
    fiscal_year: int | None
    fiscal_period: str | None
    frame: str | None
    created_at: datetime
