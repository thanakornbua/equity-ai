"""Application-level API exceptions and error code mapping."""

from dataclasses import dataclass
from http import HTTPStatus


@dataclass(frozen=True, slots=True)
class ApiException(Exception):
    """Structured exception raised by API and application services."""

    code: str
    message: str
    status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR
    detail: dict[str, object] | None = None
    retryable: bool = False
