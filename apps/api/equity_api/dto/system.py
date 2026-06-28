"""System DTOs exposed by the foundational API contract."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Readiness information for the API process."""

    status: str = Field(description="Service readiness state.")
    service: str = Field(description="Service identifier.")
    environment: str = Field(description="Configured runtime environment.")
    data_root: str = Field(description="Configured local data root.")
    model_provider: str = Field(description="Configured model provider key.")
    database_current_version: str | None = Field(description="Latest applied database migration.")
    storage_ready: bool = Field(description="Whether configured local storage is writable.")
