"""SEC metadata transfer objects."""

from dataclasses import dataclass
from datetime import date

from equity_domain.companies.models import normalize_cik


@dataclass(frozen=True, slots=True)
class SecCompanyMatch:
    """Company identity returned by SEC ticker metadata."""

    cik: str
    legal_name: str
    ticker: str
    exchange: str

    def __post_init__(self) -> None:
        """Normalize SEC company identity fields."""

        object.__setattr__(self, "cik", normalize_cik(self.cik))
        object.__setattr__(self, "legal_name", self.legal_name.strip())
        object.__setattr__(self, "ticker", self.ticker.strip().upper())
        object.__setattr__(self, "exchange", self.exchange.strip().upper())


@dataclass(frozen=True, slots=True)
class SecFilingMetadata:
    """Filing metadata item from SEC submissions."""

    accession_number: str
    form_type: str
    filed_at: date
    period_end: date | None
    primary_document: str


@dataclass(frozen=True, slots=True)
class SecCompanySubmissions:
    """SEC submissions metadata for a company."""

    cik: str
    legal_name: str
    filings: list[SecFilingMetadata]

    def __post_init__(self) -> None:
        """Normalize submission identity fields."""

        object.__setattr__(self, "cik", normalize_cik(self.cik))
        object.__setattr__(self, "legal_name", self.legal_name.strip())
