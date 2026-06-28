"""Integration tests for filing section and source chunk repositories."""

from datetime import date
from pathlib import Path

from equity_domain.companies.models import CompanyInput
from equity_domain.filings.models import (
    FilingInput,
    FilingSectionInput,
    SourceChunkInput,
)
from equity_infra.sqlite import SQLiteMigrator, SQLiteUnitOfWork, create_sqlite_engine

MIGRATIONS_PATH = Path("migrations/sqlite")


def _setup(tmp_path: Path):
    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    engine = create_sqlite_engine(database_path)

    with SQLiteUnitOfWork(engine) as uow:
        company = uow.companies.add(CompanyInput(cik="320193", legal_name="Apple Inc."))
        filing = uow.filings.upsert(
            FilingInput(
                company_id=company.id,
                accession_number="0000320193-24-000123",
                form_type="10-K",
                filed_at=date(2024, 11, 1),
                period_end=date(2024, 9, 28),
                primary_document="aapl-20240928.htm",
            )
        )
    return engine, filing


def test_filing_section_repository_persists_and_lists(tmp_path: Path) -> None:
    """Section records persist and list in sequence order."""

    engine, filing = _setup(tmp_path)

    with SQLiteUnitOfWork(engine) as uow:
        part = uow.filing_sections.add(
            FilingSectionInput(
                filing_id=filing.id,
                canonical_name="part_1",
                heading="PART I",
                sequence=0,
            )
        )
        item = uow.filing_sections.add(
            FilingSectionInput(
                filing_id=filing.id,
                canonical_name="item_1",
                heading="Item 1. Business",
                sequence=1,
                parent_id=part.id,
            )
        )

    with SQLiteUnitOfWork(engine) as uow:
        sections = uow.filing_sections.list_for_filing(filing.id)

    assert len(sections) == 2
    assert sections[0].canonical_name == "part_1"
    assert sections[1].canonical_name == "item_1"
    assert sections[1].parent_id == sections[0].id


def test_source_chunk_repository_persists_and_lists(tmp_path: Path) -> None:
    """Chunk records persist and list in chunk_index order."""

    engine, filing = _setup(tmp_path)

    with SQLiteUnitOfWork(engine) as uow:
        section = uow.filing_sections.add(
            FilingSectionInput(
                filing_id=filing.id,
                canonical_name="item_1",
                heading="Item 1. Business",
                sequence=0,
            )
        )
        uow.source_chunks.add(
            SourceChunkInput(section_id=section.id, chunk_index=0, text="First chunk.", token_count=3)
        )
        uow.source_chunks.add(
            SourceChunkInput(section_id=section.id, chunk_index=1, text="Second chunk.", token_count=3)
        )

    with SQLiteUnitOfWork(engine) as uow:
        chunks = uow.source_chunks.list_for_section(section.id)

    assert len(chunks) == 2
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1
    assert chunks[0].text == "First chunk."


def test_delete_for_filing_removes_sections_and_cascades_chunks(tmp_path: Path) -> None:
    """Deleting sections for a filing cascades to chunks."""

    engine, filing = _setup(tmp_path)

    with SQLiteUnitOfWork(engine) as uow:
        section = uow.filing_sections.add(
            FilingSectionInput(
                filing_id=filing.id,
                canonical_name="item_1",
                heading="Item 1. Business",
                sequence=0,
            )
        )
        uow.source_chunks.add(
            SourceChunkInput(section_id=section.id, chunk_index=0, text="Some text.", token_count=2)
        )
        deleted = uow.filing_sections.delete_for_filing(filing.id)

    assert deleted == 1

    with SQLiteUnitOfWork(engine) as uow:
        assert uow.filing_sections.list_for_filing(filing.id) == []
        assert uow.source_chunks.list_for_section(section.id) == []
