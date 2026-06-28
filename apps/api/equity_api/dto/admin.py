"""Admin API DTOs."""

from pydantic import BaseModel, Field


class ConfigResponse(BaseModel):
    """Sanitized runtime configuration response."""

    values: dict[str, str | int] = Field(description="Sanitized configuration values.")


class DatabaseStatusResponse(BaseModel):
    """SQLite migration status response."""

    path: str = Field(description="Configured SQLite database path.")
    current_version: str | None = Field(description="Latest applied migration version.")
    applied_versions: list[str] = Field(description="Applied migration versions.")
    migrations_path: str = Field(description="Configured migration directory.")


class ModelStatusResponse(BaseModel):
    """Configured model runtime status response."""

    provider: str = Field(description="Configured model provider key.")
    configured: bool = Field(description="Whether a runtime provider is configured.")
    details: dict[str, str | int | bool] = Field(description="Provider-specific safe details.")
