"""Unit tests for the filing download application service."""

from datetime import date
from pathlib import Path

from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine
from equity_infra.storage import ArtifactStore

from equity_api.services.companies import CompanyMetadataService
from equity_api.services.filings import FilingDownloadService
from equity_sec import SecCompanyMatch, SecCompanySubmissions, SecFilingMetadata

MIGRATIONS_PATH = Path("migrations/sqlite")


class FakeSecMetadataClient:
    """Deterministic SEC metadata client for service tests."""

    def search_companies(self, query: str) -> list[SecCompanyMatch]:
        return [
            SecCompanyMatch(cik="320193", legal_name="Apple Inc.", ticker="AAPL", exchange="Nasdaq")
        ]

    def get_company_submissions(self, cik: str) -> SecCompanySubmissions:
        return SecCompanySubmissions(
            cik=cik,
            legal_name="Apple Inc.",
            filings=[
                SecFilingMetadata(
                    accession_number="0000320193-24-000123",
                    form_type="10-K",
                    filed_at=date(2024, 11, 1),
                    period_end=date(2024, 9, 28),
                    primary_document="aapl-20240928.htm",
                )
            ],
        )

    def download_filing_document(
        self, cik: str, accession_number: str, document_name: str
    ) -> bytes:
        return b"<html><body>Apple 10-K</body></html>"


def test_download_primary_document_saves_artifact_and_updates_status(
    tmp_path: Path,
) -> None:
    """Filing download saves artifact to disk and sets status to downloaded."""

    database_path = tmp_path / "equity-ai.sqlite3"
    data_root = tmp_path / "data"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    sync_service = CompanyMetadataService(
        unit_of_work=SQLiteUnitOfWork(engine),
        sec_client=FakeSecMetadataClient(),
    )
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id

    download_service = FilingDownloadService(
        unit_of_work=SQLiteUnitOfWork(engine),
        artifact_store=ArtifactStore(data_root),
        download_client=FakeSecMetadataClient(),
    )
    download_result = download_service.download_primary_document(filing_id)

    assert download_result.filing_id == filing_id
    assert download_result.documents_saved == 1
    assert download_result.status == "downloaded"

    filing, docs = download_service.get_filing_with_documents(filing_id)
    assert filing.status == "downloaded"
    assert len(docs) == 1
    assert docs[0].document_type == "primary"
    assert docs[0].sha256 != ""
    assert (data_root / docs[0].path).exists()


def test_get_filing_with_documents_returns_filing_and_empty_docs(tmp_path: Path) -> None:
    """Filing detail returns the filing with an empty source documents list before download."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    sync_service = CompanyMetadataService(
        unit_of_work=SQLiteUnitOfWork(engine),
        sec_client=FakeSecMetadataClient(),
    )
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id

    download_service = FilingDownloadService(
        unit_of_work=SQLiteUnitOfWork(engine),
        artifact_store=ArtifactStore(tmp_path / "data"),
        download_client=FakeSecMetadataClient(),
    )
    filing, docs = download_service.get_filing_with_documents(filing_id)

    assert filing.id == filing_id
    assert filing.status == "metadata_synced"
    assert docs == []
