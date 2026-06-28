"""Filing download and parse application service."""

from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path

from equity_domain.companies.models import CompanyId
from equity_domain.filings.models import (
    FilingSection,
    FilingSectionInput,
    SourceChunkInput,
    SourceDocument,
    SourceDocumentInput,
)
from equity_infra.parsing import HtmlFilingParser
from equity_infra.sqlite import SQLiteUnitOfWork
from equity_infra.storage import ArtifactStore
from equity_sec import SecFilingDownloadClient

from equity_api.errors import ApiException


@dataclass(frozen=True, slots=True)
class FilingDownloadResult:
    """Result of downloading the primary document for a filing."""

    filing_id: int
    documents_saved: int
    status: str


@dataclass(frozen=True, slots=True)
class FilingParseResult:
    """Result of parsing a filing into sections and chunks."""

    filing_id: int
    sections_created: int
    chunks_created: int
    status: str


class FilingDownloadService:
    """Application service for downloading, storing, and parsing SEC filing documents."""

    def __init__(
        self,
        unit_of_work: SQLiteUnitOfWork,
        artifact_store: ArtifactStore,
        download_client: SecFilingDownloadClient,
    ) -> None:
        """Create the service from persistence, storage, and download dependencies."""

        self.unit_of_work = unit_of_work
        self.artifact_store = artifact_store
        self.download_client = download_client
        self._parser = HtmlFilingParser()

    def get_filing_with_documents(
        self, filing_id: int
    ) -> tuple[object, list[SourceDocument]]:
        """Return a filing and its source documents or raise a not-found error."""

        with self.unit_of_work as unit_of_work:
            filing = unit_of_work.filings.get_by_id(filing_id)
            if filing is None:
                raise ApiException(
                    code="filing.not_found",
                    message="Filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"filing_id": filing_id},
                )
            docs = unit_of_work.source_documents.list_for_filing(filing_id)
            return filing, docs

    def download_primary_document(self, filing_id: int) -> FilingDownloadResult:
        """Download the primary document for a filing and store it as an artifact."""

        with self.unit_of_work as unit_of_work:
            filing = unit_of_work.filings.get_by_id(filing_id)
            if filing is None:
                raise ApiException(
                    code="filing.not_found",
                    message="Filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"filing_id": filing_id},
                )
            company = unit_of_work.companies.get_by_id(CompanyId(int(filing.company_id)))
            if company is None:
                raise ApiException(
                    code="company.not_found",
                    message="Company for this filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"company_id": int(filing.company_id)},
                )

        content = self.download_client.download_filing_document(
            cik=company.cik,
            accession_number=filing.accession_number,
            document_name=filing.primary_document,
        )

        cik_int_str = str(int(company.cik))
        source_url = (
            f"https://www.sec.gov/Archives/edgar/data"
            f"/{cik_int_str}"
            f"/{filing.accession_number.replace('-', '')}"
            f"/{filing.primary_document}"
        )

        relative_path, sha256 = self.artifact_store.save_sec_filing_document(
            cik=company.cik,
            accession_number=filing.accession_number,
            document_name=filing.primary_document,
            content=content,
        )

        with self.unit_of_work as unit_of_work:
            unit_of_work.source_documents.add(
                SourceDocumentInput(
                    filing_id=filing.id,
                    document_type="primary",
                    path=relative_path,
                    sha256=sha256,
                    mime_type=_infer_mime_type(filing.primary_document),
                    source_url=source_url,
                )
            )
            updated_filing = unit_of_work.filings.update_status(filing_id, "downloaded")

        return FilingDownloadResult(
            filing_id=filing_id,
            documents_saved=1,
            status=updated_filing.status,
        )

    def parse_filing(self, filing_id: int) -> FilingParseResult:
        """Parse the primary document for a filing into sections and chunks.

        Requires the filing to already be in 'downloaded' status with a
        source_document record pointing to a local file.
        """

        with self.unit_of_work as unit_of_work:
            filing = unit_of_work.filings.get_by_id(filing_id)
            if filing is None:
                raise ApiException(
                    code="filing.not_found",
                    message="Filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"filing_id": filing_id},
                )
            docs = unit_of_work.source_documents.list_for_filing(filing_id)

        primary_docs = [d for d in docs if d.document_type == "primary"]
        if not primary_docs:
            raise ApiException(
                code="filing.not_downloaded",
                message="Filing has no downloaded primary document. Download first.",
                status_code=HTTPStatus.CONFLICT,
                detail={"filing_id": filing_id},
            )

        artifact_path = self.artifact_store.data_root / primary_docs[0].path
        html = artifact_path.read_bytes()
        parsed = self._parser.parse(html)

        # Persist: clear any previous parse, then write new sections and chunks
        sections_created = 0
        chunks_created = 0

        with self.unit_of_work as unit_of_work:
            unit_of_work.filing_sections.delete_for_filing(filing_id)

            # First pass: create all section records (needed for parent_id resolution)
            seq_to_section: dict[int, FilingSection] = {}
            for parsed_section in parsed.sections:
                parent_id: int | None = None
                if parsed_section.parent_sequence is not None:
                    parent = seq_to_section.get(parsed_section.parent_sequence)
                    if parent is not None:
                        parent_id = parent.id

                section = unit_of_work.filing_sections.add(
                    FilingSectionInput(
                        filing_id=filing_id,
                        canonical_name=parsed_section.canonical_name,
                        heading=parsed_section.heading,
                        sequence=parsed_section.sequence,
                        parent_id=parent_id,
                    )
                )
                seq_to_section[parsed_section.sequence] = section
                sections_created += 1

                for chunk in parsed_section.chunks:
                    unit_of_work.source_chunks.add(
                        SourceChunkInput(
                            section_id=section.id,
                            chunk_index=chunk.chunk_index,
                            text=chunk.text,
                            token_count=chunk.token_count,
                        )
                    )
                    chunks_created += 1

            updated_filing = unit_of_work.filings.update_status(filing_id, "parsed")

        return FilingParseResult(
            filing_id=filing_id,
            sections_created=sections_created,
            chunks_created=chunks_created,
            status=updated_filing.status,
        )

    def get_filing_sections(self, filing_id: int) -> list[tuple[FilingSection, int]]:
        """Return (section, chunk_count) pairs for a filing or raise not-found."""

        with self.unit_of_work as unit_of_work:
            filing = unit_of_work.filings.get_by_id(filing_id)
            if filing is None:
                raise ApiException(
                    code="filing.not_found",
                    message="Filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"filing_id": filing_id},
                )
            sections = unit_of_work.filing_sections.list_for_filing(filing_id)
            return [
                (section, len(unit_of_work.source_chunks.list_for_section(section.id)))
                for section in sections
            ]


def _infer_mime_type(filename: str) -> str | None:
    """Infer MIME type from a filing document filename extension."""

    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return {
        "htm": "text/html",
        "html": "text/html",
        "xml": "application/xml",
        "xsd": "application/xml",
        "json": "application/json",
        "pdf": "application/pdf",
        "txt": "text/plain",
    }.get(ext)
