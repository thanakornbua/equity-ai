"""Repository contracts for SEC filing metadata."""

from typing import Protocol

from equity_domain.companies.models import CompanyId
from equity_domain.filings.models import (
    Filing,
    FilingInput,
    FilingSection,
    FilingSectionInput,
    SourceChunk,
    SourceChunkInput,
    SourceDocument,
    SourceDocumentInput,
    XbrlFact,
    XbrlFactInput,
)


class FilingRepository(Protocol):
    """Persistence contract for filing metadata."""

    def upsert(self, filing: FilingInput) -> Filing:
        """Create or update filing metadata by company and accession number."""

    def get_by_id(self, filing_id: int) -> Filing | None:
        """Return a filing by its internal ID or None if not found."""

    def update_status(self, filing_id: int, status: str) -> Filing:
        """Update the status of a filing and return the updated record."""

    def list_for_company(self, company_id: CompanyId) -> list[Filing]:
        """Return filings for a company ordered by filed date descending."""


class SourceDocumentRepository(Protocol):
    """Persistence contract for raw filing artifacts."""

    def add(self, doc: SourceDocumentInput) -> SourceDocument:
        """Persist a source document record and return the created entity."""

    def list_for_filing(self, filing_id: int) -> list[SourceDocument]:
        """Return source documents for a filing."""


class FilingSectionRepository(Protocol):
    """Persistence contract for filing sections."""

    def add(self, section: FilingSectionInput) -> FilingSection:
        """Persist a filing section and return the created entity."""

    def list_for_filing(self, filing_id: int) -> list[FilingSection]:
        """Return sections for a filing ordered by sequence."""

    def get_by_id(self, section_id: int) -> FilingSection | None:
        """Return a section by its internal ID or None if not found."""

    def delete_for_filing(self, filing_id: int) -> int:
        """Delete all sections for a filing and return the count removed."""


class SourceChunkRepository(Protocol):
    """Persistence contract for retrieval-sized text chunks."""

    def add(self, chunk: SourceChunkInput) -> SourceChunk:
        """Persist a source chunk and return the created entity."""

    def list_for_section(self, section_id: int) -> list[SourceChunk]:
        """Return chunks for a section ordered by chunk index."""


class XbrlFactRepository(Protocol):
    """Persistence contract for XBRL financial facts."""

    def add(self, fact: XbrlFactInput) -> XbrlFact:
        """Persist one XBRL fact and return the created entity."""

    def add_batch(self, facts: list[XbrlFactInput]) -> int:
        """Persist multiple XBRL facts and return the count inserted."""

    def delete_for_filing(self, filing_id: int) -> int:
        """Delete all XBRL facts for a filing and return the count removed."""

    def list_for_filing(
        self,
        filing_id: int,
        taxonomy: str | None = None,
        concept: str | None = None,
        limit: int = 200,
    ) -> list[XbrlFact]:
        """Return XBRL facts for a filing with optional filters."""
