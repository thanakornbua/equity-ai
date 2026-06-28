"""Domain models for company identity."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import NewType

CompanyId = NewType("CompanyId", int)


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""

    return datetime.now(tz=UTC)


def normalize_cik(value: str | int) -> str:
    """Normalize a SEC CIK to the canonical ten-digit string representation."""

    raw_value = str(value).strip()
    if not raw_value.isdigit():
        raise ValueError("CIK must contain only digits")
    if len(raw_value) > 10:
        raise ValueError("CIK must not exceed ten digits")
    return raw_value.zfill(10)


def normalize_ticker(value: str) -> str:
    """Normalize a listed security ticker for identity matching."""

    ticker = value.strip().upper()
    if not ticker:
        raise ValueError("ticker must not be empty")
    return ticker


@dataclass(frozen=True, slots=True)
class CompanyInput:
    """Input required to create a company identity."""

    cik: str
    legal_name: str

    def __post_init__(self) -> None:
        """Validate and normalize company input fields."""

        normalized_name = self.legal_name.strip()
        if not normalized_name:
            raise ValueError("legal name must not be empty")
        object.__setattr__(self, "cik", normalize_cik(self.cik))
        object.__setattr__(self, "legal_name", normalized_name)


@dataclass(frozen=True, slots=True)
class Company:
    """A persisted issuer identity."""

    id: CompanyId
    cik: str
    legal_name: str
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        """Validate normalized persisted company fields."""

        object.__setattr__(self, "cik", normalize_cik(self.cik))
        if not self.legal_name.strip():
            raise ValueError("legal name must not be empty")


@dataclass(frozen=True, slots=True)
class CompanyAlias:
    """A searchable company alias or former name."""

    id: int
    company_id: CompanyId
    alias: str
    alias_type: str
    created_at: datetime

    def __post_init__(self) -> None:
        """Validate alias fields."""

        alias = self.alias.strip()
        alias_type = self.alias_type.strip()
        if not alias:
            raise ValueError("alias must not be empty")
        if not alias_type:
            raise ValueError("alias type must not be empty")
        object.__setattr__(self, "alias", alias)
        object.__setattr__(self, "alias_type", alias_type)


@dataclass(frozen=True, slots=True)
class Security:
    """A listed or historical security identifier for a company."""

    id: int
    company_id: CompanyId
    ticker: str
    exchange: str
    security_type: str
    active: bool
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        """Validate and normalize security fields."""

        exchange = self.exchange.strip().upper()
        security_type = self.security_type.strip()
        if not exchange:
            raise ValueError("exchange must not be empty")
        if not security_type:
            raise ValueError("security type must not be empty")
        object.__setattr__(self, "ticker", normalize_ticker(self.ticker))
        object.__setattr__(self, "exchange", exchange)
        object.__setattr__(self, "security_type", security_type)
