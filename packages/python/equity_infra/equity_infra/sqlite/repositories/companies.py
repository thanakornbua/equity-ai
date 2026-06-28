"""SQLite implementation of the company repository."""

from __future__ import annotations

from datetime import UTC, datetime

from equity_domain.companies.models import (
    Company,
    CompanyAlias,
    CompanyId,
    CompanyInput,
    Security,
    normalize_cik,
    normalize_ticker,
)
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from equity_infra.sqlite.models import CompanyAliasRecord, CompanyRecord, SecurityRecord


class SQLiteCompanyRepository:
    """SQLModel-backed company repository."""

    def __init__(self, session: Session) -> None:
        """Create a repository bound to an existing unit-of-work session."""

        self.session = session

    def add(self, company: CompanyInput) -> Company:
        """Persist a company and return the stored entity."""

        timestamp = datetime.now(tz=UTC)
        record = CompanyRecord(
            cik=company.cik,
            legal_name=company.legal_name,
            created_at=timestamp,
            updated_at=timestamp,
        )
        self.session.add(record)
        self._flush()
        return self._company_from_record(record)

    def get_by_id(self, company_id: CompanyId) -> Company | None:
        """Return a company by internal identifier."""

        record = self.session.get(CompanyRecord, int(company_id))
        return self._company_from_record(record) if record else None

    def get_by_cik(self, cik: str) -> Company | None:
        """Return a company by normalized CIK."""

        statement = select(CompanyRecord).where(CompanyRecord.cik == normalize_cik(cik))
        record = self.session.exec(statement).first()
        return self._company_from_record(record) if record else None

    def get_by_ticker(self, ticker: str) -> Company | None:
        """Return a company by active ticker."""

        statement = (
            select(CompanyRecord)
            .join(SecurityRecord, SecurityRecord.company_id == CompanyRecord.id)
            .where(
                SecurityRecord.ticker == normalize_ticker(ticker),
                SecurityRecord.active.is_(True),
            )
        )
        record = self.session.exec(statement).first()
        return self._company_from_record(record) if record else None

    def list(self) -> list[Company]:
        """Return all companies ordered by legal name."""

        records = self.session.exec(select(CompanyRecord).order_by(CompanyRecord.legal_name)).all()
        return [self._company_from_record(record) for record in records]

    def search(self, query: str) -> list[Company]:
        """Return companies matching CIK, legal name, alias, or ticker."""

        normalized_query = query.strip()
        if not normalized_query:
            return self.list()
        pattern = f"%{normalized_query.upper()}%"
        statement = (
            select(CompanyRecord)
            .outerjoin(SecurityRecord, SecurityRecord.company_id == CompanyRecord.id)
            .outerjoin(CompanyAliasRecord, CompanyAliasRecord.company_id == CompanyRecord.id)
            .where(
                (CompanyRecord.cik.like(f"%{normalized_query}%"))
                | (CompanyRecord.legal_name.ilike(f"%{normalized_query}%"))
                | (SecurityRecord.ticker.like(pattern))
                | (CompanyAliasRecord.alias.ilike(f"%{normalized_query}%"))
            )
            .order_by(CompanyRecord.legal_name)
            .distinct()
        )
        records = self.session.exec(statement).all()
        return [self._company_from_record(record) for record in records]

    def add_alias(self, company_id: CompanyId, alias: str, alias_type: str) -> CompanyAlias:
        """Persist an alias for a company."""

        record = CompanyAliasRecord(
            company_id=int(company_id),
            alias=alias.strip(),
            alias_type=alias_type.strip(),
            created_at=datetime.now(tz=UTC),
        )
        self.session.add(record)
        self._flush()
        return self._alias_from_record(record)

    def list_aliases(self, company_id: CompanyId) -> list[CompanyAlias]:
        """Return aliases for a company ordered by alias text."""

        statement = (
            select(CompanyAliasRecord)
            .where(CompanyAliasRecord.company_id == int(company_id))
            .order_by(CompanyAliasRecord.alias)
        )
        records = self.session.exec(statement).all()
        return [self._alias_from_record(record) for record in records]

    def add_security(
        self,
        company_id: CompanyId,
        ticker: str,
        exchange: str,
        security_type: str,
        active: bool,
    ) -> Security:
        """Persist a listed or historical security for a company."""

        timestamp = datetime.now(tz=UTC)
        record = SecurityRecord(
            company_id=int(company_id),
            ticker=normalize_ticker(ticker),
            exchange=exchange.strip().upper(),
            security_type=security_type.strip(),
            active=active,
            created_at=timestamp,
            updated_at=timestamp,
        )
        self.session.add(record)
        self._flush()
        return self._security_from_record(record)

    def list_securities(self, company_id: CompanyId) -> list[Security]:
        """Return securities for a company ordered by active status and ticker."""

        statement = (
            select(SecurityRecord)
            .where(SecurityRecord.company_id == int(company_id))
            .order_by(SecurityRecord.active.desc(), SecurityRecord.ticker)
        )
        records = self.session.exec(statement).all()
        return [self._security_from_record(record) for record in records]

    def _flush(self) -> None:
        """Flush pending writes and map integrity errors to ValueError."""

        try:
            self.session.flush()
        except IntegrityError as exc:
            raise ValueError("company identity persistence constraint failed") from exc

    def _company_from_record(self, record: CompanyRecord) -> Company:
        """Map a SQLModel company record to a domain company."""

        if record.id is None:
            raise ValueError("persisted company record is missing id")
        return Company(
            id=CompanyId(record.id),
            cik=record.cik,
            legal_name=record.legal_name,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )

    def _alias_from_record(self, record: CompanyAliasRecord) -> CompanyAlias:
        """Map a SQLModel alias record to a domain alias."""

        if record.id is None:
            raise ValueError("persisted company alias record is missing id")
        return CompanyAlias(
            id=record.id,
            company_id=CompanyId(record.company_id),
            alias=record.alias,
            alias_type=record.alias_type,
            created_at=record.created_at,
        )

    def _security_from_record(self, record: SecurityRecord) -> Security:
        """Map a SQLModel security record to a domain security."""

        if record.id is None:
            raise ValueError("persisted security record is missing id")
        return Security(
            id=record.id,
            company_id=CompanyId(record.company_id),
            ticker=record.ticker,
            exchange=record.exchange,
            security_type=record.security_type,
            active=record.active,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
