"""Unit tests for company metadata sync service."""

from datetime import date
from pathlib import Path

from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine

from equity_api.services.companies import CompanyMetadataService
from equity_sec import SecCompanyMatch, SecCompanySubmissions, SecFilingMetadata

MIGRATIONS_PATH = Path("migrations/sqlite")


class FakeSecMetadataClient:
    """Deterministic SEC metadata client for service tests."""

    def search_companies(self, query: str) -> list[SecCompanyMatch]:
        """Return a single Apple match."""

        return [
            SecCompanyMatch(
                cik="320193",
                legal_name="Apple Inc.",
                ticker="AAPL",
                exchange="Nasdaq",
            )
        ]

    def get_company_submissions(self, cik: str) -> SecCompanySubmissions:
        """Return deterministic Apple filing metadata."""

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


def test_sync_company_persists_identity_security_and_filings(tmp_path: Path) -> None:
    """Company sync persists SEC identity and filing metadata."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    service = CompanyMetadataService(
        unit_of_work=SQLiteUnitOfWork(create_sqlite_engine(database_path)),
        sec_client=FakeSecMetadataClient(),
    )

    result = service.sync_company("AAPL")
    filings = service.list_filings(int(result.company.id))

    assert result.company.cik == "0000320193"
    assert result.securities[0].ticker == "AAPL"
    assert result.filings_synced == 1
    assert filings[0].accession_number == "0000320193-24-000123"
