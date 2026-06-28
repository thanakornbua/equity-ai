"""Shared API response and error envelope models."""

from pydantic import BaseModel, Field


class ApiError(BaseModel):
    """Machine-readable API error returned to clients."""

    code: str = Field(description="Stable machine-readable error code.")
    message: str = Field(description="User-safe error message.")
    detail: dict[str, object] | None = Field(default=None, description="Structured error detail.")
    trace_id: str = Field(description="Request trace identifier.")
    retryable: bool = Field(description="Whether retrying may resolve the error.")


class ResponseMeta(BaseModel):
    """Metadata attached to every JSON response envelope."""

    trace_id: str = Field(description="Request trace identifier.")
    warnings: list[str] = Field(default_factory=list, description="Non-fatal response warnings.")


class ApiEnvelope[DataT](BaseModel):
    """Standard JSON envelope for successful API responses."""

    data: DataT = Field(description="Response payload.")
    meta: ResponseMeta = Field(description="Response metadata.")
    errors: list[ApiError] = Field(default_factory=list, description="Partial response errors.")


class ErrorEnvelope(BaseModel):
    """Standard JSON envelope for failed API responses."""

    data: None = Field(default=None, description="No payload is returned for failed requests.")
    meta: ResponseMeta = Field(description="Response metadata.")
    errors: list[ApiError] = Field(description="Request errors.")
