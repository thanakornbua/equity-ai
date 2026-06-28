"""SQLite unit-of-work implementation."""

from collections.abc import Callable

from sqlalchemy import Engine
from sqlmodel import Session

from equity_infra.sqlite.repositories.companies import SQLiteCompanyRepository
from equity_infra.sqlite.repositories.filing_sections import (
    SQLiteFilingSectionRepository,
    SQLiteSourceChunkRepository,
)
from equity_infra.sqlite.repositories.filings import SQLiteFilingRepository
from equity_infra.sqlite.repositories.source_documents import SQLiteSourceDocumentRepository
from equity_infra.sqlite.repositories.xbrl_facts import SQLiteXbrlFactRepository


class SQLiteUnitOfWork:
    """SQLModel-backed unit of work for SQLite transactions."""

    def __init__(
        self,
        engine: Engine,
        session_factory: Callable[[Engine], Session] = Session,
    ) -> None:
        """Create a unit of work bound to a SQLAlchemy engine."""

        self.engine = engine
        self.session_factory = session_factory
        self.session: Session | None = None
        self.companies: SQLiteCompanyRepository
        self.filings: SQLiteFilingRepository
        self.source_documents: SQLiteSourceDocumentRepository
        self.filing_sections: SQLiteFilingSectionRepository
        self.source_chunks: SQLiteSourceChunkRepository
        self.xbrl_facts: SQLiteXbrlFactRepository

    def __enter__(self) -> "SQLiteUnitOfWork":
        """Open a session and repository set."""

        self.session = self.session_factory(self.engine)
        self.companies = SQLiteCompanyRepository(self.session)
        self.filings = SQLiteFilingRepository(self.session)
        self.source_documents = SQLiteSourceDocumentRepository(self.session)
        self.filing_sections = SQLiteFilingSectionRepository(self.session)
        self.source_chunks = SQLiteSourceChunkRepository(self.session)
        self.xbrl_facts = SQLiteXbrlFactRepository(self.session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> bool | None:
        """Commit successful transactions and roll back failed transactions."""

        if self.session is None:
            return None
        try:
            if exc_type is None:
                self.commit()
            else:
                self.rollback()
        finally:
            self.session.close()
            self.session = None
        return None

    def commit(self) -> None:
        """Commit pending writes."""

        self._require_session().commit()

    def rollback(self) -> None:
        """Roll back pending writes."""

        self._require_session().rollback()

    def _require_session(self) -> Session:
        """Return the active session or raise a clear lifecycle error."""

        if self.session is None:
            raise RuntimeError("unit of work is not active")
        return self.session
