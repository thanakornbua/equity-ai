"""Reversible SQLite migration runner."""

import re
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

MIGRATION_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    applied_at TEXT NOT NULL
);
"""

MIGRATION_DIR_PATTERN = re.compile(r"^(?P<version>[0-9]{4})_(?P<name>[a-z0-9_]+)$")


@dataclass(frozen=True, slots=True)
class Migration:
    """A reversible SQLite migration loaded from disk."""

    version: str
    name: str
    up_sql: str
    down_sql: str


class SQLiteMigrator:
    """Apply and roll back reviewed SQLite migration files."""

    def __init__(self, database_path: Path, migrations_path: Path) -> None:
        """Create a migrator for one database and migration directory."""

        self.database_path = database_path
        self.migrations_path = migrations_path

    def apply_all(self) -> list[str]:
        """Apply all pending migrations and return applied versions."""

        applied: list[str] = []
        with self._connect() as connection:
            self._ensure_migration_table(connection)
            applied_versions = self._applied_versions(connection)
            for migration in self._load_migrations():
                if migration.version in applied_versions:
                    continue
                self._apply_migration(connection, migration)
                applied.append(migration.version)
        return applied

    def rollback_last(self) -> str | None:
        """Roll back the most recently applied migration and return its version."""

        with self._connect() as connection:
            self._ensure_migration_table(connection)
            current_version = self.current_version(connection)
            if current_version is None:
                return None
            migrations = {migration.version: migration for migration in self._load_migrations()}
            migration = migrations[current_version]
            with connection:
                self._execute_script(connection, migration.down_sql)
                connection.execute(
                    "DELETE FROM schema_migrations WHERE version = ?",
                    (migration.version,),
                )
            return migration.version

    def applied_versions(self) -> list[str]:
        """Return applied migration versions in ascending order."""

        with self._connect() as connection:
            self._ensure_migration_table(connection)
            return self._applied_versions(connection)

    def current_version(self, connection: sqlite3.Connection | None = None) -> str | None:
        """Return the latest applied migration version."""

        if connection is None:
            with self._connect() as owned_connection:
                self._ensure_migration_table(owned_connection)
                return self.current_version(owned_connection)
        row = connection.execute(
            "SELECT version FROM schema_migrations ORDER BY version DESC LIMIT 1"
        ).fetchone()
        return str(row[0]) if row else None

    def _connect(self) -> sqlite3.Connection:
        """Open a configured SQLite connection."""

        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    def _ensure_migration_table(self, connection: sqlite3.Connection) -> None:
        """Create the migration ledger if it does not exist."""

        connection.execute(MIGRATION_TABLE_SQL)
        connection.commit()

    def _applied_versions(self, connection: sqlite3.Connection) -> list[str]:
        """Return applied versions from an open connection."""

        rows = connection.execute(
            "SELECT version FROM schema_migrations ORDER BY version"
        ).fetchall()
        return [str(row[0]) for row in rows]

    def _load_migrations(self) -> list[Migration]:
        """Load migrations from disk in version order."""

        if not self.migrations_path.exists():
            raise FileNotFoundError(f"migration path does not exist: {self.migrations_path}")
        migrations: list[Migration] = []
        for path in sorted(self.migrations_path.iterdir()):
            if not path.is_dir():
                continue
            match = MIGRATION_DIR_PATTERN.match(path.name)
            if match is None:
                continue
            up_path = path / "up.sql"
            down_path = path / "down.sql"
            if not up_path.is_file() or not down_path.is_file():
                raise FileNotFoundError(f"migration {path.name} must include up.sql and down.sql")
            migrations.append(
                Migration(
                    version=match.group("version"),
                    name=match.group("name"),
                    up_sql=up_path.read_text(encoding="utf-8"),
                    down_sql=down_path.read_text(encoding="utf-8"),
                )
            )
        return migrations

    def _apply_migration(self, connection: sqlite3.Connection, migration: Migration) -> None:
        """Apply one migration and record it in the ledger."""

        applied_at = datetime.now(tz=UTC).isoformat()
        with connection:
            self._execute_script(connection, migration.up_sql)
            connection.execute(
                """
                INSERT INTO schema_migrations (version, name, applied_at)
                VALUES (?, ?, ?)
                """,
                (migration.version, migration.name, applied_at),
            )

    def _execute_script(self, connection: sqlite3.Connection, sql: str) -> None:
        """Execute semicolon-delimited migration statements inside the active transaction."""

        for statement in sql.split(";"):
            normalized_statement = statement.strip()
            if normalized_statement:
                connection.execute(normalized_statement)
