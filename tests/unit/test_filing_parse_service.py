"""Unit tests for the filing parse service."""

from datetime import date
from pathlib import Path

from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine
from equity_infra.storage import ArtifactStore

from equity_api.services.companies import CompanyMetadataService
from equity_api.services.filings import FilingDownloadService
from equity_sec import SecCompanyMatch, SecCompanySubmissions, SecFilingMetadata

MIGRATIONS_PATH = Path("migrations/sqlite")
FIXTURE_HTML = Path("tests/fixtures/sec/sample_10k.html").read_bytes()


class FakeSecClient:
    def search_companies(self, query: str) -> list[SecCompanyMatch]:
        return [SecCompanyMatch(cik="320193", legal_name="Apple Inc.", ticker="AAPL", exchange="Nasdaq")]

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

    def download_filing_document(self, cik: str, accession_number: str, document_name: str) -> bytes:
        return FIXTURE_HTML


def _bootstrap(tmp_path: Path):
    database_path = tmp_path / "equity-ai.sqlite3"
    data_root = tmp_path / "data"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)
    client = FakeSecClient()
    sync_service = CompanyMetadataService(unit_of_work=SQLiteUnitOfWork(engine), sec_client=client)
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id
    download_service = FilingDownloadService(
        unit_of_work=SQLiteUnitOfWork(engine),
        artifact_store=ArtifactStore(data_root),
        download_client=client,
    )
    download_service.download_primary_document(filing_id)
    return download_service, filing_id


def test_parse_filing_creates_sections_and_chunks(tmp_path: Path) -> None:
    """Parsing a downloaded filing persists sections and chunks."""

    service, filing_id = _bootstrap(tmp_path)
    result = service.parse_filing(filing_id)

    assert result.status == "parsed"
    assert result.sections_created > 0
    assert result.chunks_created > 0


def test_parse_filing_includes_canonical_sections(tmp_path: Path) -> None:
    """Parsed sections include canonical PART and Item names from the fixture."""

    service, filing_id = _bootstrap(tmp_path)
    service.parse_filing(filing_id)

    sections = service.get_filing_sections(filing_id)
    canonical_names = {s.canonical_name for s, _ in sections}
    assert "part_1" in canonical_names
    assert "item_1" in canonical_names
    assert "item_1a" in canonical_names
    assert "item_7" in canonical_names


def test_parse_filing_sets_parent_ids(tmp_path: Path) -> None:
    """Item sections reference their PART parent after parsing."""

    service, filing_id = _bootstrap(tmp_path)
    service.parse_filing(filing_id)

    sections_with_counts = service.get_filing_sections(filing_id)
    section_map = {s.canonical_name: s for s, _ in sections_with_counts}

    assert section_map["item_1"].parent_id == section_map["part_1"].id


def test_parse_filing_records_chunk_counts(tmp_path: Path) -> None:
    """Sections with body text report non-zero chunk counts."""

    service, filing_id = _bootstrap(tmp_path)
    service.parse_filing(filing_id)

    sections_with_counts = service.get_filing_sections(filing_id)
    item_1 = next((s, c) for s, c in sections_with_counts if s.canonical_name == "item_1")
    assert item_1[1] > 0


def test_parse_filing_is_idempotent(tmp_path: Path) -> None:
    """Parsing the same filing twice replaces prior sections rather than doubling them."""

    service, filing_id = _bootstrap(tmp_path)
    first = service.parse_filing(filing_id)
    second = service.parse_filing(filing_id)

    assert first.sections_created == second.sections_created
    assert first.chunks_created == second.chunks_created

    sections_with_counts = service.get_filing_sections(filing_id)
    assert len(sections_with_counts) == first.sections_created


def test_parse_filing_not_downloaded_raises_conflict(tmp_path: Path) -> None:
    """Parsing a filing that has not been downloaded raises a conflict error."""

    from equity_api.errors import ApiException

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)
    client = FakeSecClient()
    sync_service = CompanyMetadataService(unit_of_work=SQLiteUnitOfWork(engine), sec_client=client)
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id

    service = FilingDownloadService(
        unit_of_work=SQLiteUnitOfWork(engine),
        artifact_store=ArtifactStore(tmp_path / "data"),
        download_client=client,
    )

    try:
        service.parse_filing(filing_id)
        assert False, "Expected ApiException"
    except ApiException as exc:
        assert exc.code == "filing.not_downloaded"
