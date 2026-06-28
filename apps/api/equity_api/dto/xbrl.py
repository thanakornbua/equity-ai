"""XBRL fact API DTOs."""

from pydantic import BaseModel, Field


class XbrlFactResponse(BaseModel):
    """One XBRL financial fact from a SEC filing."""

    id: int = Field(description="Internal fact identifier.")
    filing_id: int = Field(description="Filing this fact belongs to.")
    taxonomy: str = Field(description="XBRL taxonomy (us-gaap, dei, ifrs-full).")
    concept: str = Field(description="XBRL concept name.")
    label: str | None = Field(description="Human-readable concept label.")
    unit: str = Field(description="Unit of measure (USD, shares, pure).")
    value: str = Field(description="Raw string representation of the fact value.")
    numeric_value: float | None = Field(description="Parsed numeric value if applicable.")
    period_start: str | None = Field(description="Period start date for duration facts.")
    period_end: str = Field(description="Period end or instant date.")
    fiscal_year: int | None = Field(description="Fiscal year (e.g., 2024).")
    fiscal_period: str | None = Field(description="Fiscal period (FY, Q1, Q2, Q3, Q4).")
    frame: str | None = Field(description="SEC CY frame string.")


class XbrlExtractResponse(BaseModel):
    """Result of a XBRL fact extraction request."""

    filing_id: int = Field(description="Internal filing identifier.")
    facts_created: int = Field(description="Number of XBRL facts persisted.")
    status: str = Field(description="Updated filing status.")
