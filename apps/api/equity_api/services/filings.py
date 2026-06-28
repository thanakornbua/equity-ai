"""Filing download application service."""

from dataclasses import dataclass
from http import HTTPStatus

from equity_domain.companies.models import CompanyId
from equity_domain.filings.models import SourceDocument, SourceDocumentInput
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


class FilingDownloadService:
    """Application service for downloading and storing raw SEC filing documents."""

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
