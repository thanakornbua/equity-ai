"""SEC client contracts."""

from typing import Protocol

from equity_sec.models import SecCompanyMatch, SecCompanySubmissions


class SecMetadataClient(Protocol):
    """Client contract for SEC company and submissions metadata."""

    def search_companies(self, query: str) -> list[SecCompanyMatch]:
        """Return SEC company matches for a ticker, CIK, or name query."""

    def get_company_submissions(self, cik: str) -> SecCompanySubmissions:
        """Return SEC submissions metadata for one company CIK."""


class SecFilingDownloadClient(Protocol):
    """Client contract for downloading raw SEC filing documents."""

    def download_filing_document(
        self, cik: str, accession_number: str, document_name: str
    ) -> bytes:
        """Download a raw filing document from SEC EDGAR archives."""
