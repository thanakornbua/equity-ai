"""SQLite implementation of the filing section repository."""

from datetime import UTC, datetime

from equity_domain.filings.models import (
    FilingSection,
    FilingSectionInput,
    SourceChunk,
    SourceChunkInput,
)
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, delete, select

from equity_infra.sqlite.models import FilingSectionRecord, SourceChunkRecord


class SQLiteFilingSectionRepository:
    """SQLModel-backed filing section repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, section: FilingSectionInput) -> FilingSection:
        """Persist a filing section and return the created entity."""

        record = FilingSectionRecord(
            filing_id=section.filing_id,
            parent_id=section.parent_id,
            canonical_name=section.canonical_name,
            heading=section.heading,
            sequence=section.sequence,
            source_location=section.source_location,
            created_at=datetime.now(tz=UTC),
        )
        self.session.add(record)
        self._flush()
        return self._section_from_record(record)

    def list_for_filing(self, filing_id: int) -> list[FilingSection]:
        """Return sections for a filing ordered by sequence."""

        statement = (
            select(FilingSectionRecord)
            .where(FilingSectionRecord.filing_id == filing_id)
            .order_by(FilingSectionRecord.sequence)
        )
        records = self.session.exec(statement).all()
        return [self._section_from_record(r) for r in records]

    def get_by_id(self, section_id: int) -> FilingSection | None:
        """Return a section by its internal ID or None if not found."""

        record = self.session.get(FilingSectionRecord, section_id)
        return self._section_from_record(record) if record is not None else None

    def delete_for_filing(self, filing_id: int) -> int:
        """Delete all sections (and cascaded chunks) for a filing."""

        statement = delete(FilingSectionRecord).where(
            FilingSectionRecord.filing_id == filing_id
        )
        result = self.session.exec(statement)  # type: ignore[call-overload]
        return result.rowcount

    def _flush(self) -> None:
        try:
            self.session.flush()
        except IntegrityError as exc:
            raise ValueError("filing section persistence constraint failed") from exc

    def _section_from_record(self, record: FilingSectionRecord) -> FilingSection:
        if record.id is None:
            raise ValueError("persisted filing section record is missing id")
        return FilingSection(
            id=record.id,
            filing_id=record.filing_id,
            parent_id=record.parent_id,
            canonical_name=record.canonical_name or "",
            heading=record.heading,
            sequence=record.sequence,
            source_location=record.source_location,
            created_at=record.created_at,
        )


class SQLiteSourceChunkRepository:
    """SQLModel-backed source chunk repository."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, chunk: SourceChunkInput) -> SourceChunk:
        """Persist a source chunk and return the created entity."""

        record = SourceChunkRecord(
            section_id=chunk.section_id,
            chunk_index=chunk.chunk_index,
            text=chunk.text,
            token_count=chunk.token_count,
            source_location=chunk.source_location,
            created_at=datetime.now(tz=UTC),
        )
        self.session.add(record)
        self._flush()
        return self._chunk_from_record(record)

    def list_for_section(self, section_id: int) -> list[SourceChunk]:
        """Return chunks for a section ordered by chunk_index."""

        statement = (
            select(SourceChunkRecord)
            .where(SourceChunkRecord.section_id == section_id)
            .order_by(SourceChunkRecord.chunk_index)
        )
        records = self.session.exec(statement).all()
        return [self._chunk_from_record(r) for r in records]

    def _flush(self) -> None:
        try:
            self.session.flush()
        except IntegrityError as exc:
            raise ValueError("source chunk persistence constraint failed") from exc

    def _chunk_from_record(self, record: SourceChunkRecord) -> SourceChunk:
        if record.id is None:
            raise ValueError("persisted source chunk record is missing id")
        return SourceChunk(
            id=record.id,
            section_id=record.section_id,
            chunk_index=record.chunk_index,
            text=record.text,
            token_count=record.token_count,
            source_location=record.source_location,
            created_at=record.created_at,
        )
