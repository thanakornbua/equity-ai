"""Company and filing API DTOs."""

from datetime import date

from pydantic import BaseModel, Field


class SecurityResponse(BaseModel):
    """Listed security response."""

    ticker: str = Field(description="Ticker symbol.")
    exchange: str = Field(description="Exchange code.")
    security_type: str = Field(description="Security type.")
    active: bool = Field(description="Whether the security is active.")


class CompanyResponse(BaseModel):
    """Company identity response."""

    id: int = Field(description="Internal company identifier.")
    cik: str = Field(description="Ten-digit SEC CIK.")
    legal_name: str = Field(description="Company legal name.")
    securities: list[SecurityResponse] = Field(description="Known securities.")


class SecCompanyMatchResponse(BaseModel):
    """SEC company search match response."""

    cik: str = Field(description="Ten-digit SEC CIK.")
    legal_name: str = Field(description="Company legal name.")
    ticker: str = Field(description="Ticker symbol.")
    exchange: str = Field(description="Exchange code.")


class CompanySearchResponse(BaseModel):
    """Combined local and SEC company search response."""

    local: list[CompanyResponse] = Field(description="Companies already stored locally.")
    sec_matches: list[SecCompanyMatchResponse] = Field(
        description="Matches from SEC ticker metadata."
    )


class CompanySyncRequest(BaseModel):
    """Request to sync SEC company submissions metadata."""

    query: str = Field(min_length=1, description="Ticker, CIK, or company name.")


class CompanySyncResponse(BaseModel):
    """Result of syncing SEC company submissions metadata."""

    company: CompanyResponse = Field(description="Local company identity.")
    filings_synced: int = Field(description="Number of filing metadata rows upserted.")


class FilingResponse(BaseModel):
    """SEC filing metadata response."""

    id: int = Field(description="Internal filing identifier.")
    company_id: int = Field(description="Internal company identifier.")
    accession_number: str = Field(description="SEC accession number.")
    form_type: str = Field(description="SEC form type.")
    filed_at: date = Field(description="Filing date.")
    period_end: date | None = Field(description="Reported period end date.")
    primary_document: str = Field(description="Primary filing document filename.")
    is_amendment: bool = Field(description="Whether this is an amended filing.")
    status: str = Field(description="Local metadata status.")
