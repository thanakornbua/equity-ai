"""Unit tests for company identity domain behavior."""

import pytest
from equity_domain.companies.models import CompanyInput, normalize_cik, normalize_ticker


def test_normalize_cik_left_pads_to_ten_digits() -> None:
    """CIKs are stored in canonical ten-digit SEC form."""

    assert normalize_cik("320193") == "0000320193"


def test_normalize_cik_rejects_non_digits() -> None:
    """CIKs containing non-digit characters are invalid."""

    with pytest.raises(ValueError, match="CIK must contain only digits"):
        normalize_cik("AAPL")


def test_company_input_strips_legal_name() -> None:
    """Company creation input normalizes CIK and trims the issuer name."""

    company = CompanyInput(cik="789019", legal_name="  Microsoft Corporation  ")

    assert company.cik == "0000789019"
    assert company.legal_name == "Microsoft Corporation"


def test_normalize_ticker_uppercases_symbols() -> None:
    """Security tickers are normalized for matching."""

    assert normalize_ticker(" aapl ") == "AAPL"
