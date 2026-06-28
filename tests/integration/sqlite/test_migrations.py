"""Integration tests for SQLite migrations."""

import sqlite3
from pathlib import Path

from equity_infra.sqlite.migrations import SQLiteMigrator

MIGRATIONS_PATH = Path("migrations/sqlite")


def test_apply_and_rollback_metadata_migrations(tmp_path: Path) -> None:
    """Identity, filing metadata, and source document migrations apply and roll back cleanly."""

    database_path = tmp_path / "equity-ai.sqlite3"
    migrator = SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH)

    assert migrator.apply_all() == ["0001", "0002", "0003", "0004", "0005"]
    assert migrator.current_version() == "0005"

    with sqlite3.connect(database_path) as connection:
        table_names = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
            )
        }

    assert {
        "schema_migrations",
        "companies",
        "company_aliases",
        "securities",
        "filings",
        "source_documents",
        "filing_sections",
        "source_chunks",
        "xbrl_facts",
    } <= table_names

    assert migrator.rollback_last() == "0005"
    assert migrator.current_version() == "0004"

    with sqlite3.connect(database_path) as connection:
        table_names = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
            )
        }

    assert "xbrl_facts" not in table_names
    assert "filing_sections" in table_names
    assert "source_chunks" in table_names
    assert "source_documents" in table_names
    assert "filings" in table_names
    assert "companies" in table_names
    assert "schema_migrations" in table_names
