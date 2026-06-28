"""HTTP SEC metadata client."""

from datetime import date

import httpx
from equity_domain.companies.models import normalize_cik
from equity_sec.models import SecCompanyMatch, SecCompanySubmissions, SecFilingMetadata

SEC_BASE_URL = "https://www.sec.gov"
SEC_DATA_URL = "https://data.sec.gov"
SEC_ARCHIVES_URL = "https://www.sec.gov/Archives/edgar/data"


class HttpSecMetadataClient:
    """HTTP client for SEC company ticker and submissions metadata."""

    def __init__(self, user_agent: str, timeout_seconds: float = 20.0) -> None:
        """Create a SEC metadata client with the required SEC user agent."""

        self.user_agent = user_agent
        self.timeout_seconds = timeout_seconds

    def search_companies(self, query: str) -> list[SecCompanyMatch]:
        """Return SEC company matches for a ticker, CIK, or name query."""

        normalized_query = query.strip().upper()
        if not normalized_query:
            return []
        response = self._get(f"{SEC_BASE_URL}/files/company_tickers_exchange.json")
        payload = response.json()
        fields = list(payload["fields"])
        matches: list[SecCompanyMatch] = []
        for row in payload["data"]:
            item = dict(zip(fields, row, strict=True))
            cik = normalize_cik(item["cik"])
            name = str(item["name"])
            ticker = str(item["ticker"])
            exchange = str(item["exchange"])
            if (
                normalized_query in ticker.upper()
                or normalized_query in name.upper()
                or normalized_query in cik
            ):
                matches.append(
                    SecCompanyMatch(
                        cik=cik,
                        legal_name=name,
                        ticker=ticker,
                        exchange=exchange,
                    )
                )
        return matches[:25]

    def get_company_submissions(self, cik: str) -> SecCompanySubmissions:
        """Return SEC submissions metadata for one company CIK."""

        normalized_cik = normalize_cik(cik)
        response = self._get(f"{SEC_DATA_URL}/submissions/CIK{normalized_cik}.json")
        payload = response.json()
        recent = payload["filings"]["recent"]
        filings: list[SecFilingMetadata] = []
        for index, accession_number in enumerate(recent["accessionNumber"]):
            filings.append(
                SecFilingMetadata(
                    accession_number=str(accession_number),
                    form_type=str(recent["form"][index]),
                    filed_at=date.fromisoformat(str(recent["filingDate"][index])),
                    period_end=self._optional_date(recent["reportDate"][index]),
                    primary_document=str(recent["primaryDocument"][index]),
                )
            )
        return SecCompanySubmissions(
            cik=normalized_cik,
            legal_name=str(payload["name"]),
            filings=filings,
        )

    def get_company_xbrl_facts(self, cik: str) -> dict:
        """Fetch all XBRL facts for a company from the SEC companyfacts API."""

        normalized_cik = normalize_cik(cik)
        response = self._get(f"{SEC_DATA_URL}/api/xbrl/companyfacts/CIK{normalized_cik}.json")
        return response.json()

    def download_filing_document(
        self, cik: str, accession_number: str, document_name: str
    ) -> bytes:
        """Download a raw filing document from SEC EDGAR archives."""

        cik_int = str(int(normalize_cik(cik)))
        accession_path = accession_number.replace("-", "")
        url = f"{SEC_ARCHIVES_URL}/{cik_int}/{accession_path}/{document_name}"
        response = self._get(url)
        return response.content

    def _get(self, url: str) -> httpx.Response:
        """Execute an SEC GET request with required headers."""

        response = httpx.get(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept-Encoding": "gzip, deflate",
                "Host": url.split("/")[2],
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return response

    def _optional_date(self, value: object) -> date | None:
        """Parse optional SEC date fields."""

        text = str(value).strip()
        return date.fromisoformat(text) if text else None
