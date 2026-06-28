"""Integration tests for company identity repositories."""

from datetime import date
from pathlib import Path

import pytest
from equity_domain.companies.models import CompanyInput
from equity_domain.filings.models import FilingInput
from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine

MIGRATIONS_PATH = Path("migrations/sqlite")


def test_company_repository_persists_identity_aliases_and_securities(tmp_path: Path) -> None:
    """Company identity data persists through the unit-of-work boundary."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with SQLiteUnitOfWork(engine) as unit_of_work:
        company = unit_of_work.companies.add(CompanyInput(cik="320193", legal_name="Apple Inc."))
        unit_of_work.companies.add_alias(company.id, "Apple Computer, Inc.", "former_name")
        unit_of_work.companies.add_security(company.id, "aapl", "nasdaq", "common_stock", True)

    with SQLiteUnitOfWork(engine) as unit_of_work:
        loaded_company = unit_of_work.companies.get_by_cik("0000320193")
        assert loaded_company is not None
        assert loaded_company.legal_name == "Apple Inc."
        assert unit_of_work.companies.list() == [loaded_company]

        aliases = unit_of_work.companies.list_aliases(loaded_company.id)
        assert aliases[0].alias == "Apple Computer, Inc."
        assert aliases[0].alias_type == "former_name"

        securities = unit_of_work.companies.list_securities(loaded_company.id)
        assert securities[0].ticker == "AAPL"
        assert securities[0].exchange == "NASDAQ"
        assert securities[0].active is True


def test_unit_of_work_rolls_back_on_error(tmp_path: Path) -> None:
    """Writes inside a failed unit of work are rolled back."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with pytest.raises(RuntimeError, match="abort transaction"):
        with SQLiteUnitOfWork(engine) as unit_of_work:
            unit_of_work.companies.add(
                CompanyInput(cik="789019", legal_name="Microsoft Corporation")
            )
            raise RuntimeError("abort transaction")

    with SQLiteUnitOfWork(engine) as unit_of_work:
        assert unit_of_work.companies.get_by_cik("0000789019") is None


def test_filing_repository_upserts_metadata(tmp_path: Path) -> None:
    """Filing metadata upserts by company and accession number."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with SQLiteUnitOfWork(engine) as unit_of_work:
        company = unit_of_work.companies.add(CompanyInput(cik="320193", legal_name="Apple Inc."))
        first = unit_of_work.filings.upsert(
            FilingInput(
                company_id=company.id,
                accession_number="0000320193-24-000123",
                form_type="10-K",
                filed_at=date(2024, 11, 1),
                period_end=date(2024, 9, 28),
                primary_document="aapl-20240928.htm",
            )
        )
        second = unit_of_work.filings.upsert(
            FilingInput(
                company_id=company.id,
                accession_number="0000320193-24-000123",
                form_type="10-K/A",
                filed_at=date(2024, 11, 2),
                period_end=date(2024, 9, 28),
                primary_document="aapl-20240928x10ka.htm",
            )
        )

    with SQLiteUnitOfWork(engine) as unit_of_work:
        filings = unit_of_work.filings.list_for_company(company.id)

    assert first.id == second.id
    assert len(filings) == 1
    assert filings[0].form_type == "10-K/A"
    assert filings[0].is_amendment is True
