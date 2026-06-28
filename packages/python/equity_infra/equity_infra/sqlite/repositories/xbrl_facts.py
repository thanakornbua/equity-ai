"""SQLite repository for XBRL financial facts."""

from datetime import date, datetime

from sqlalchemy import delete
from sqlmodel import Session, select

from equity_domain.filings.models import XbrlFact, XbrlFactInput
from equity_infra.sqlite.models import XbrlFactRecord


class SQLiteXbrlFactRepository:
    """SQLite-backed persistence for XBRL financial facts."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, fact: XbrlFactInput) -> XbrlFact:
        record = XbrlFactRecord(
            filing_id=fact.filing_id,
            taxonomy=fact.taxonomy,
            concept=fact.concept,
            label=fact.label,
            unit=fact.unit,
            value=fact.value,
            numeric_value=fact.numeric_value,
            period_start=fact.period_start.isoformat() if fact.period_start else None,
            period_end=fact.period_end.isoformat(),
            fiscal_year=fact.fiscal_year,
            fiscal_period=fact.fiscal_period,
            frame=fact.frame,
            created_at=datetime.utcnow(),
        )
        self._session.add(record)
        self._session.flush()
        return _fact_from_record(record)

    def add_batch(self, facts: list[XbrlFactInput]) -> int:
        now = datetime.utcnow()
        records = [
            XbrlFactRecord(
                filing_id=f.filing_id,
                taxonomy=f.taxonomy,
                concept=f.concept,
                label=f.label,
                unit=f.unit,
                value=f.value,
                numeric_value=f.numeric_value,
                period_start=f.period_start.isoformat() if f.period_start else None,
                period_end=f.period_end.isoformat(),
                fiscal_year=f.fiscal_year,
                fiscal_period=f.fiscal_period,
                frame=f.frame,
                created_at=now,
            )
            for f in facts
        ]
        for r in records:
            self._session.add(r)
        self._session.flush()
        return len(records)

    def delete_for_filing(self, filing_id: int) -> int:
        stmt = delete(XbrlFactRecord).where(XbrlFactRecord.filing_id == filing_id)
        result = self._session.execute(stmt)
        return result.rowcount

    def list_for_filing(
        self,
        filing_id: int,
        taxonomy: str | None = None,
        concept: str | None = None,
        limit: int = 200,
    ) -> list[XbrlFact]:
        stmt = select(XbrlFactRecord).where(XbrlFactRecord.filing_id == filing_id)
        if taxonomy:
            stmt = stmt.where(XbrlFactRecord.taxonomy == taxonomy)
        if concept:
            stmt = stmt.where(XbrlFactRecord.concept.contains(concept))
        stmt = stmt.order_by(XbrlFactRecord.taxonomy, XbrlFactRecord.concept, XbrlFactRecord.period_end).limit(limit)
        return [_fact_from_record(r) for r in self._session.exec(stmt).all()]


def _fact_from_record(record: XbrlFactRecord) -> XbrlFact:
    return XbrlFact(
        id=record.id,
        filing_id=record.filing_id,
        taxonomy=record.taxonomy,
        concept=record.concept,
        label=record.label,
        unit=record.unit,
        value=record.value,
        numeric_value=record.numeric_value,
        period_start=date.fromisoformat(record.period_start) if record.period_start else None,
        period_end=date.fromisoformat(record.period_end),
        fiscal_year=record.fiscal_year,
        fiscal_period=record.fiscal_period,
        frame=record.frame,
        created_at=record.created_at,
    )
