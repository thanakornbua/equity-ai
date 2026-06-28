"""Unit-of-work contract for transactional application services."""

from typing import Protocol, Self

from equity_domain.companies.repository import CompanyRepository
from equity_domain.filings.repository import FilingRepository


class UnitOfWork(Protocol):
    """Transaction boundary coordinating repository writes."""

    companies: CompanyRepository
    filings: FilingRepository

    def __enter__(self) -> Self:
        """Enter a transactional unit of work."""

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: object | None,
    ) -> bool | None:
        """Commit or roll back the transaction when leaving the context."""

    def commit(self) -> None:
        """Commit pending writes."""

    def rollback(self) -> None:
        """Roll back pending writes."""
