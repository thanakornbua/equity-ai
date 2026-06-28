"""SQLite engine factory and connection configuration."""

from pathlib import Path
from sqlite3 import Connection as SQLiteConnection

from sqlalchemy import Engine, event
from sqlalchemy.engine import Connection
from sqlmodel import create_engine


def configure_sqlite_connection(dbapi_connection: SQLiteConnection, _record: object) -> None:
    """Apply required PRAGMAs to every SQLite connection."""

    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("PRAGMA journal_mode = WAL")
    cursor.execute("PRAGMA busy_timeout = 5000")
    cursor.close()


def create_sqlite_engine(database_path: Path) -> Engine:
    """Create a SQLModel engine configured for local-first SQLite operation."""

    database_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    event.listen(engine, "connect", configure_sqlite_connection)
    return engine


def configure_sqlite_pragmas(connection: Connection) -> None:
    """Apply SQLite PRAGMAs to an existing SQLAlchemy connection."""

    connection.exec_driver_sql("PRAGMA foreign_keys = ON")
    connection.exec_driver_sql("PRAGMA journal_mode = WAL")
    connection.exec_driver_sql("PRAGMA busy_timeout = 5000")
