"""Unit tests for SQLite migration loading behavior."""

from pathlib import Path

import pytest
from equity_infra.sqlite.migrations import SQLiteMigrator


def test_migrator_rejects_missing_migration_path(tmp_path: Path) -> None:
    """A missing migration directory fails clearly before touching the database."""

    migrator = SQLiteMigrator(
        database_path=tmp_path / "test.sqlite3",
        migrations_path=tmp_path / "missing",
    )

    with pytest.raises(FileNotFoundError, match="migration path does not exist"):
        migrator.apply_all()
