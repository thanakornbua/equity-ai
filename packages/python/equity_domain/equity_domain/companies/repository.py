"""Repository contracts for company identity persistence."""

from __future__ import annotations

from typing import Protocol

from equity_domain.companies.models import Company, CompanyAlias, CompanyId, CompanyInput, Security


class CompanyRepository(Protocol):
    """Persistence contract for company identity data."""

    def add(self, company: CompanyInput) -> Company:
        """Persist a company and return the stored entity."""

    def get_by_id(self, company_id: CompanyId) -> Company | None:
        """Return a company by internal identifier."""

    def get_by_cik(self, cik: str) -> Company | None:
        """Return a company by normalized CIK."""

    def get_by_ticker(self, ticker: str) -> Company | None:
        """Return a company by active ticker."""

    def list(self) -> list[Company]:
        """Return all companies ordered by legal name."""

    def search(self, query: str) -> list[Company]:
        """Return companies matching CIK, legal name, alias, or ticker."""

    def add_alias(self, company_id: CompanyId, alias: str, alias_type: str) -> CompanyAlias:
        """Persist an alias for a company."""

    def list_aliases(self, company_id: CompanyId) -> list[CompanyAlias]:
        """Return aliases for a company ordered by alias text."""

    def add_security(
        self,
        company_id: CompanyId,
        ticker: str,
        exchange: str,
        security_type: str,
        active: bool,
    ) -> Security:
        """Persist a listed or historical security for a company."""

    def list_securities(self, company_id: CompanyId) -> list[Security]:
        """Return securities for a company ordered by active status and ticker."""
