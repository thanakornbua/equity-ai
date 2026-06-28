"""Admin diagnostics endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from equity_api.dependencies.services import get_admin_service
from equity_api.dto.admin import ConfigResponse, DatabaseStatusResponse, ModelStatusResponse
from equity_api.dto.envelope import ApiEnvelope, ResponseMeta
from equity_api.services.admin import AdminService

router = APIRouter(prefix="/admin", tags=["admin"])
AdminServiceDependency = Annotated[AdminService, Depends(get_admin_service)]


@router.get(
    "/config",
    operation_id="get_admin_config",
    summary="Get sanitized runtime configuration",
    response_model=ApiEnvelope[ConfigResponse],
)
def get_admin_config(
    request: Request,
    service: AdminServiceDependency,
) -> ApiEnvelope[ConfigResponse]:
    """Return sanitized runtime configuration values."""

    return ApiEnvelope(
        data=ConfigResponse(values=service.sanitized_config()),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.get(
    "/database",
    operation_id="get_admin_database_status",
    summary="Get SQLite migration status",
    response_model=ApiEnvelope[DatabaseStatusResponse],
)
def get_admin_database_status(
    request: Request,
    service: AdminServiceDependency,
) -> ApiEnvelope[DatabaseStatusResponse]:
    """Return configured SQLite migration status."""

    status = service.database_status()
    return ApiEnvelope(
        data=DatabaseStatusResponse(
            path=status.path,
            current_version=status.current_version,
            applied_versions=status.applied_versions,
            migrations_path=status.migrations_path,
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )


@router.get(
    "/models",
    operation_id="get_admin_model_status",
    summary="Get configured model runtime status",
    response_model=ApiEnvelope[ModelStatusResponse],
)
def get_admin_model_status(
    request: Request,
    service: AdminServiceDependency,
) -> ApiEnvelope[ModelStatusResponse]:
    """Return configured model runtime status without contacting providers."""

    status = service.model_status()
    return ApiEnvelope(
        data=ModelStatusResponse(
            provider=status.provider,
            configured=status.configured,
            details=status.details,
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )
