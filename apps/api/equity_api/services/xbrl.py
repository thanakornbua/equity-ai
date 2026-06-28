"""XBRL financial fact extraction application service."""

from dataclasses import dataclass
from datetime import date
from http import HTTPStatus

from equity_domain.companies.models import CompanyId
from equity_domain.filings.models import XbrlFact, XbrlFactInput
from equity_infra.sqlite import SQLiteUnitOfWork
from equity_sec import SecXbrlClient

from equity_api.errors import ApiException


@dataclass(frozen=True, slots=True)
class XbrlExtractResult:
    """Result of extracting XBRL facts from a filing."""

    filing_id: int
    facts_created: int
    status: str


class XbrlExtractionService:
    """Application service for fetching and storing XBRL financial facts."""

    def __init__(
        self,
        unit_of_work: SQLiteUnitOfWork,
        xbrl_client: SecXbrlClient,
    ) -> None:
        self._uow = unit_of_work
        self._xbrl_client = xbrl_client

    def extract_xbrl_facts(self, filing_id: int) -> XbrlExtractResult:
        """Fetch company XBRL facts from SEC, filter to this filing, and persist."""

        with self._uow as uow:
            filing = uow.filings.get_by_id(filing_id)
            if filing is None:
                raise ApiException(
                    code="filing.not_found",
                    message="Filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"filing_id": filing_id},
                )
            if filing.status not in {"downloaded", "parsed", "xbrl_extracted"}:
                raise ApiException(
                    code="filing.not_downloaded",
                    message="Filing must be downloaded before XBRL extraction.",
                    status_code=HTTPStatus.CONFLICT,
                    detail={"filing_id": filing_id, "status": filing.status},
                )
            company = uow.companies.get_by_id(CompanyId(int(filing.company_id)))

        if company is None:
            raise ApiException(
                code="company.not_found",
                message="Company for this filing was not found.",
                status_code=HTTPStatus.NOT_FOUND,
                detail={"company_id": int(filing.company_id)},
            )

        raw = self._xbrl_client.get_company_xbrl_facts(company.cik)
        accession_number = filing.accession_number
        facts = _parse_companyfacts(filing_id, accession_number, raw)

        with self._uow as uow:
            uow.xbrl_facts.delete_for_filing(filing_id)
            count = uow.xbrl_facts.add_batch(facts)
            updated = uow.filings.update_status(filing_id, "xbrl_extracted")

        return XbrlExtractResult(
            filing_id=filing_id,
            facts_created=count,
            status=updated.status,
        )

    def list_xbrl_facts(
        self,
        filing_id: int,
        taxonomy: str | None = None,
        concept: str | None = None,
        limit: int = 200,
    ) -> list[XbrlFact]:
        """Return stored XBRL facts for a filing with optional filters."""

        with self._uow as uow:
            filing = uow.filings.get_by_id(filing_id)
            if filing is None:
                raise ApiException(
                    code="filing.not_found",
                    message="Filing was not found.",
                    status_code=HTTPStatus.NOT_FOUND,
                    detail={"filing_id": filing_id},
                )
            return uow.xbrl_facts.list_for_filing(
                filing_id=filing_id,
                taxonomy=taxonomy,
                concept=concept,
                limit=limit,
            )


def _parse_companyfacts(
    filing_id: int,
    accession_number: str,
    raw: dict,
) -> list[XbrlFactInput]:
    """Extract XbrlFactInput records from SEC companyfacts JSON for one filing."""

    inputs: list[XbrlFactInput] = []
    facts_by_taxonomy: dict = raw.get("facts", {})

    for taxonomy, concepts in facts_by_taxonomy.items():
        for concept, concept_data in concepts.items():
            label: str | None = concept_data.get("label")
            units_by_measure: dict = concept_data.get("units", {})

            for unit, observations in units_by_measure.items():
                for obs in observations:
                    if obs.get("accn") != accession_number:
                        continue

                    end_str: str | None = obs.get("end")
                    if not end_str:
                        continue

                    val = obs.get("val")
                    numeric_value: float | None = float(val) if val is not None else None
                    value_str = str(val) if val is not None else ""

                    start_str: str | None = obs.get("start")
                    period_start = date.fromisoformat(start_str) if start_str else None
                    period_end = date.fromisoformat(end_str)

                    inputs.append(
                        XbrlFactInput(
                            filing_id=filing_id,
                            taxonomy=taxonomy,
                            concept=concept,
                            label=label,
                            unit=unit,
                            value=value_str,
                            numeric_value=numeric_value,
                            period_start=period_start,
                            period_end=period_end,
                            fiscal_year=obs.get("fy"),
                            fiscal_period=obs.get("fp"),
                            frame=obs.get("frame"),
                        )
                    )

    return inputs
