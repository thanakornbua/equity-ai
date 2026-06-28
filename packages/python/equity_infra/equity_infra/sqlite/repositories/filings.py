"""SQLite implementation of the filing repository."""

from datetime import UTC, date, datetime

from equity_domain.companies.models import CompanyId
from equity_domain.filings.models import Filing, FilingInput
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from equity_infra.sqlite.models import FilingRecord


class SQLiteFilingRepository:
    """SQLModel-backed filing metadata repository."""

    def __init__(self, session: Session) -> None:
        """Create a repository bound to an existing unit-of-work session."""

        self.session = session

    def upsert(self, filing: FilingInput) -> Filing:
        """Create or update filing metadata by company and accession number."""

        statement = select(FilingRecord).where(
            FilingRecord.company_id == int(filing.company_id),
            FilingRecord.accession_number == filing.accession_number,
        )
        record = self.session.exec(statement).first()
        timestamp = datetime.now(tz=UTC)
        if record is None:
            record = FilingRecord(
                company_id=int(filing.company_id),
                accession_number=filing.accession_number,
                form_type=filing.form_type,
                filed_at=filing.filed_at.isoformat(),
                period_end=filing.period_end.isoformat() if filing.period_end else None,
                primary_document=filing.primary_document,
                is_amendment=filing.is_amendment,
                status="metadata_synced",
                created_at=timestamp,
                updated_at=timestamp,
            )
            self.session.add(record)
        else:
            record.form_type = filing.form_type
            record.filed_at = filing.filed_at.isoformat()
            record.period_end = filing.period_end.isoformat() if filing.period_end else None
            record.primary_document = filing.primary_document
            record.is_amendment = filing.is_amendment
            record.status = "metadata_synced"
            record.updated_at = timestamp
        self._flush()
        return self._filing_from_record(record)

    def get_by_id(self, filing_id: int) -> Filing | None:
        """Return a filing by its internal ID or None if not found."""

        record = self.session.get(FilingRecord, filing_id)
        return self._filing_from_record(record) if record is not None else None

    def update_status(self, filing_id: int, status: str) -> Filing:
        """Update the status of a filing and return the updated record."""

        record = self.session.get(FilingRecord, filing_id)
        if record is None:
            raise ValueError(f"filing {filing_id} not found")
        record.status = status
        record.updated_at = datetime.now(tz=UTC)
        self._flush()
        return self._filing_from_record(record)

    def list_for_company(self, company_id: CompanyId) -> list[Filing]:
        """Return filings for a company ordered by filed date descending."""

        statement = (
            select(FilingRecord)
            .where(FilingRecord.company_id == int(company_id))
            .order_by(FilingRecord.filed_at.desc(), FilingRecord.accession_number.desc())
        )
        records = self.session.exec(statement).all()
        return [self._filing_from_record(record) for record in records]

    def _flush(self) -> None:
        """Flush pending writes and map integrity errors to ValueError."""

        try:
            self.session.flush()
        except IntegrityError as exc:
            raise ValueError("filing metadata persistence constraint failed") from exc

    def _filing_from_record(self, record: FilingRecord) -> Filing:
        """Map a SQLModel filing record to a domain filing."""

        if record.id is None:
            raise ValueError("persisted filing record is missing id")
        return Filing(
            id=record.id,
            company_id=CompanyId(record.company_id),
            accession_number=record.accession_number,
            form_type=record.form_type,
            filed_at=date.fromisoformat(record.filed_at),
            period_end=date.fromisoformat(record.period_end) if record.period_end else None,
            primary_document=record.primary_document,
            is_amendment=record.is_amendment,
            status=record.status,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
