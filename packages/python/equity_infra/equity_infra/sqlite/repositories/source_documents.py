"""SQLite implementation of the source document repository."""

from datetime import UTC, datetime
from pathlib import Path

from equity_domain.filings.models import SourceDocument, SourceDocumentInput
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from equity_infra.sqlite.models import SourceDocumentRecord


class SQLiteSourceDocumentRepository:
    """SQLModel-backed source document repository."""

    def __init__(self, session: Session) -> None:
        """Create a repository bound to an existing unit-of-work session."""

        self.session = session

    def add(self, doc: SourceDocumentInput) -> SourceDocument:
        """Persist a source document record and return the created entity."""

        record = SourceDocumentRecord(
            filing_id=doc.filing_id,
            document_type=doc.document_type,
            path=str(doc.path),
            sha256=doc.sha256,
            mime_type=doc.mime_type,
            source_url=doc.source_url,
            created_at=datetime.now(tz=UTC),
        )
        self.session.add(record)
        self._flush()
        return self._doc_from_record(record)

    def list_for_filing(self, filing_id: int) -> list[SourceDocument]:
        """Return source documents for a filing."""

        statement = select(SourceDocumentRecord).where(
            SourceDocumentRecord.filing_id == filing_id
        )
        records = self.session.exec(statement).all()
        return [self._doc_from_record(record) for record in records]

    def _flush(self) -> None:
        """Flush pending writes and map integrity errors to ValueError."""

        try:
            self.session.flush()
        except IntegrityError as exc:
            raise ValueError("source document persistence constraint failed") from exc

    def _doc_from_record(self, record: SourceDocumentRecord) -> SourceDocument:
        """Map a SQLModel source document record to a domain object."""

        if record.id is None:
            raise ValueError("persisted source document record is missing id")
        return SourceDocument(
            id=record.id,
            filing_id=record.filing_id,
            document_type=record.document_type,
            path=Path(record.path),
            sha256=record.sha256,
            mime_type=record.mime_type,
            source_url=record.source_url,
            created_at=record.created_at,
        )
