"""Integration tests for the SQLite XBRL fact repository."""

from datetime import date
from pathlib import Path

from equity_domain.filings.models import XbrlFactInput
from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine
from equity_sec import SecCompanyMatch, SecCompanySubmissions, SecFilingMetadata

from equity_api.services.companies import CompanyMetadataService

MIGRATIONS_PATH = Path("migrations/sqlite")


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


def _setup_filing(tmp_path: Path):
    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)
    client = FakeSecClient()
    sync_service = CompanyMetadataService(unit_of_work=SQLiteUnitOfWork(engine), sec_client=client)
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id
    return SQLiteUnitOfWork(engine), filing_id


def test_xbrl_fact_add_and_list(tmp_path: Path) -> None:
    """Persisted XBRL facts are retrievable by filing_id."""
    uow, filing_id = _setup_filing(tmp_path)

    input_fact = XbrlFactInput(
        filing_id=filing_id,
        taxonomy="us-gaap",
        concept="NetIncomeLoss",
        label="Net Income",
        unit="USD",
        value="93736000000",
        numeric_value=93736000000.0,
        period_end=date(2024, 9, 28),
        period_start=date(2023, 9, 25),
        fiscal_year=2024,
        fiscal_period="FY",
        frame="CY2024",
    )

    with uow as u:
        fact = u.xbrl_facts.add(input_fact)

    assert fact.id is not None
    assert fact.concept == "NetIncomeLoss"
    assert fact.numeric_value == 93736000000.0
    assert fact.period_start == date(2023, 9, 25)

    with uow as u:
        facts = u.xbrl_facts.list_for_filing(filing_id)

    assert len(facts) == 1
    assert facts[0].id == fact.id


def test_xbrl_fact_batch_insert(tmp_path: Path) -> None:
    """Batch insert persists all facts and returns correct count."""
    uow, filing_id = _setup_filing(tmp_path)

    inputs = [
        XbrlFactInput(
            filing_id=filing_id,
            taxonomy="us-gaap",
            concept=f"Concept{i}",
            label=None,
            unit="USD",
            value=str(i * 1000),
            numeric_value=float(i * 1000),
            period_end=date(2024, 9, 28),
        )
        for i in range(5)
    ]

    with uow as u:
        count = u.xbrl_facts.add_batch(inputs)
        assert count == 5

    with uow as u:
        facts = u.xbrl_facts.list_for_filing(filing_id)
    assert len(facts) == 5


def test_xbrl_fact_delete_for_filing(tmp_path: Path) -> None:
    """Deleting XBRL facts for a filing removes all records for that filing."""
    uow, filing_id = _setup_filing(tmp_path)

    with uow as u:
        u.xbrl_facts.add_batch([
            XbrlFactInput(
                filing_id=filing_id,
                taxonomy="us-gaap",
                concept="Revenue",
                label=None,
                unit="USD",
                value="1000",
                numeric_value=1000.0,
                period_end=date(2024, 9, 28),
            )
        ])

    with uow as u:
        deleted = u.xbrl_facts.delete_for_filing(filing_id)
    assert deleted == 1

    with uow as u:
        remaining = u.xbrl_facts.list_for_filing(filing_id)
    assert remaining == []
