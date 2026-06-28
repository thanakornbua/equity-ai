"""Integration tests for the source document repository."""

from datetime import date
from pathlib import Path

from equity_domain.companies.models import CompanyInput
from equity_domain.filings.models import FilingInput, SourceDocumentInput
from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine

MIGRATIONS_PATH = Path("migrations/sqlite")


def test_source_document_repository_persists_and_lists(tmp_path: Path) -> None:
    """Source document records persist through the unit-of-work boundary."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with SQLiteUnitOfWork(engine) as unit_of_work:
        company = unit_of_work.companies.add(CompanyInput(cik="320193", legal_name="Apple Inc."))
        filing = unit_of_work.filings.upsert(
            FilingInput(
                company_id=company.id,
                accession_number="0000320193-24-000123",
                form_type="10-K",
                filed_at=date(2024, 11, 1),
                period_end=date(2024, 9, 28),
                primary_document="aapl-20240928.htm",
            )
        )
        doc = unit_of_work.source_documents.add(
            SourceDocumentInput(
                filing_id=filing.id,
                document_type="primary",
                path=Path("raw/sec/320193/000032019324000123/aapl-20240928.htm"),
                sha256="a" * 64,
                mime_type="text/html",
                source_url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm",
            )
        )

    with SQLiteUnitOfWork(engine) as unit_of_work:
        docs = unit_of_work.source_documents.list_for_filing(filing.id)

    assert len(docs) == 1
    assert docs[0].id == doc.id
    assert docs[0].document_type == "primary"
    assert str(docs[0].path) == "raw/sec/320193/000032019324000123/aapl-20240928.htm"
    assert docs[0].sha256 == "a" * 64
    assert docs[0].mime_type == "text/html"


def test_filing_repository_get_by_id_returns_filing(tmp_path: Path) -> None:
    """Filing get_by_id returns the persisted record."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with SQLiteUnitOfWork(engine) as unit_of_work:
        company = unit_of_work.companies.add(CompanyInput(cik="789019", legal_name="Microsoft"))
        created = unit_of_work.filings.upsert(
            FilingInput(
                company_id=company.id,
                accession_number="0000789019-24-000001",
                form_type="10-K",
                filed_at=date(2024, 7, 30),
                period_end=date(2024, 6, 30),
                primary_document="msft-20240630.htm",
            )
        )

    with SQLiteUnitOfWork(engine) as unit_of_work:
        found = unit_of_work.filings.get_by_id(created.id)
        missing = unit_of_work.filings.get_by_id(99999)

    assert found is not None
    assert found.id == created.id
    assert found.form_type == "10-K"
    assert missing is None


def test_filing_repository_update_status(tmp_path: Path) -> None:
    """Filing update_status persists the new status."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with SQLiteUnitOfWork(engine) as unit_of_work:
        company = unit_of_work.companies.add(CompanyInput(cik="320193", legal_name="Apple Inc."))
        filing = unit_of_work.filings.upsert(
            FilingInput(
                company_id=company.id,
                accession_number="0000320193-24-000123",
                form_type="10-K",
                filed_at=date(2024, 11, 1),
                period_end=date(2024, 9, 28),
                primary_document="aapl-20240928.htm",
            )
        )
        assert filing.status == "metadata_synced"
        updated = unit_of_work.filings.update_status(filing.id, "downloaded")

    assert updated.status == "downloaded"
    assert updated.id == filing.id
