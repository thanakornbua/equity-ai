"""Unit tests for the XBRL extraction service."""

from datetime import date
from pathlib import Path

from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine

from equity_api.services.companies import CompanyMetadataService
from equity_api.services.filings import FilingDownloadService
from equity_api.services.xbrl import XbrlExtractionService
from equity_infra.storage import ArtifactStore
from equity_sec import SecCompanyMatch, SecCompanySubmissions, SecFilingMetadata

MIGRATIONS_PATH = Path("migrations/sqlite")
FIXTURE_HTML = Path("tests/fixtures/sec/sample_10k.html").read_bytes()

SAMPLE_COMPANYFACTS = {
    "cik": 320193,
    "entityName": "Apple Inc.",
    "facts": {
        "us-gaap": {
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "label": "Revenue",
                "description": "Revenue from contract with customer",
                "units": {
                    "USD": [
                        {
                            "accn": "0000320193-24-000123",
                            "end": "2024-09-28",
                            "start": "2023-09-25",
                            "val": 391035000000,
                            "fy": 2024,
                            "fp": "FY",
                            "form": "10-K",
                            "frame": "CY2024",
                        },
                        {
                            "accn": "0000320193-23-000106",
                            "end": "2023-09-30",
                            "start": "2022-09-25",
                            "val": 383285000000,
                            "fy": 2023,
                            "fp": "FY",
                            "form": "10-K",
                        },
                    ]
                },
            },
            "NetIncomeLoss": {
                "label": "Net Income",
                "description": "The portion of profit or loss for the period.",
                "units": {
                    "USD": [
                        {
                            "accn": "0000320193-24-000123",
                            "end": "2024-09-28",
                            "start": "2023-09-25",
                            "val": 93736000000,
                            "fy": 2024,
                            "fp": "FY",
                            "form": "10-K",
                        }
                    ]
                },
            },
        },
        "dei": {
            "EntityCommonStockSharesOutstanding": {
                "label": "Shares Outstanding",
                "description": "Common shares outstanding.",
                "units": {
                    "shares": [
                        {
                            "accn": "0000320193-24-000123",
                            "end": "2024-10-18",
                            "val": 15116786000,
                            "fy": 2024,
                            "fp": "FY",
                            "form": "10-K",
                        }
                    ]
                },
            }
        },
    },
}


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

    def get_company_xbrl_facts(self, cik: str) -> dict:
        return SAMPLE_COMPANYFACTS


def _bootstrap(tmp_path: Path):
    database_path = tmp_path / "equity-ai.sqlite3"
    data_root = tmp_path / "data"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)
    client = FakeSecClient()
    sync_service = CompanyMetadataService(unit_of_work=SQLiteUnitOfWork(engine), sec_client=client)
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id
    uow = SQLiteUnitOfWork(engine)
    FilingDownloadService(
        unit_of_work=uow,
        artifact_store=ArtifactStore(data_root),
        download_client=client,
    ).download_primary_document(filing_id)
    xbrl_service = XbrlExtractionService(unit_of_work=uow, xbrl_client=client)
    return xbrl_service, filing_id


def test_extract_xbrl_facts_persists_facts(tmp_path: Path) -> None:
    """Extracting XBRL creates fact records and returns xbrl_extracted status."""
    service, filing_id = _bootstrap(tmp_path)
    result = service.extract_xbrl_facts(filing_id)

    assert result.status == "xbrl_extracted"
    assert result.facts_created == 3  # 2 us-gaap + 1 dei


def test_extract_xbrl_filters_to_accession(tmp_path: Path) -> None:
    """Only facts matching the filing's accession number are persisted."""
    service, filing_id = _bootstrap(tmp_path)
    service.extract_xbrl_facts(filing_id)

    facts = service.list_xbrl_facts(filing_id)
    # The 2023 10-K observation for Revenue should not appear
    accessions = {f.fiscal_year for f in facts}
    assert 2024 in accessions
    # Only 3 facts (not 4 — the 2023 Revenue entry is from a different accession)
    assert len(facts) == 3


def test_extract_xbrl_is_idempotent(tmp_path: Path) -> None:
    """Extracting XBRL twice replaces prior facts rather than doubling them."""
    service, filing_id = _bootstrap(tmp_path)
    first = service.extract_xbrl_facts(filing_id)
    second = service.extract_xbrl_facts(filing_id)

    assert first.facts_created == second.facts_created
    assert len(service.list_xbrl_facts(filing_id)) == first.facts_created


def test_list_xbrl_facts_taxonomy_filter(tmp_path: Path) -> None:
    """Taxonomy filter returns only facts from the requested taxonomy."""
    service, filing_id = _bootstrap(tmp_path)
    service.extract_xbrl_facts(filing_id)

    us_gaap_facts = service.list_xbrl_facts(filing_id, taxonomy="us-gaap")
    dei_facts = service.list_xbrl_facts(filing_id, taxonomy="dei")

    assert all(f.taxonomy == "us-gaap" for f in us_gaap_facts)
    assert all(f.taxonomy == "dei" for f in dei_facts)
    assert len(us_gaap_facts) == 2
    assert len(dei_facts) == 1


def test_list_xbrl_facts_concept_filter(tmp_path: Path) -> None:
    """Concept substring filter narrows results to matching concepts."""
    service, filing_id = _bootstrap(tmp_path)
    service.extract_xbrl_facts(filing_id)

    revenue_facts = service.list_xbrl_facts(filing_id, concept="Revenue")
    assert len(revenue_facts) == 1
    assert "Revenue" in revenue_facts[0].concept


def test_xbrl_fact_values(tmp_path: Path) -> None:
    """Revenue fact has correct numeric value and period dates."""
    service, filing_id = _bootstrap(tmp_path)
    service.extract_xbrl_facts(filing_id)

    facts = service.list_xbrl_facts(filing_id, concept="Revenue")
    assert len(facts) == 1
    fact = facts[0]
    assert fact.numeric_value == 391035000000.0
    assert fact.period_end.isoformat() == "2024-09-28"
    assert fact.period_start is not None
    assert fact.unit == "USD"
    assert fact.fiscal_period == "FY"


def test_extract_xbrl_not_downloaded_raises(tmp_path: Path) -> None:
    """Extracting XBRL for a non-downloaded filing raises a conflict error."""
    from equity_api.errors import ApiException

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)
    client = FakeSecClient()
    sync_service = CompanyMetadataService(unit_of_work=SQLiteUnitOfWork(engine), sec_client=client)
    result = sync_service.sync_company("AAPL")
    filing_id = sync_service.list_filings(int(result.company.id))[0].id

    service = XbrlExtractionService(unit_of_work=SQLiteUnitOfWork(engine), xbrl_client=client)

    try:
        service.extract_xbrl_facts(filing_id)
        assert False, "Expected ApiException"
    except ApiException as exc:
        assert exc.code == "filing.not_downloaded"
