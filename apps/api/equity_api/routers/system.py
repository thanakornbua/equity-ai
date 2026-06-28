"""System endpoints for service readiness and diagnostics."""

from typing import Annotated

from equity_core.config import AppConfig
from fastapi import APIRouter, Depends, Request

from equity_api.dependencies.config import get_config
from equity_api.dependencies.services import get_admin_service
from equity_api.dto.envelope import ApiEnvelope, ResponseMeta
from equity_api.dto.system import HealthResponse
from equity_api.services.admin import AdminService

router = APIRouter(prefix="/system", tags=["system"])
ConfigDependency = Annotated[AppConfig, Depends(get_config)]
AdminServiceDependency = Annotated[AdminService, Depends(get_admin_service)]


@router.get(
    "/health",
    operation_id="get_system_health",
    summary="Get API readiness",
    response_model=ApiEnvelope[HealthResponse],
)
def get_system_health(
    request: Request,
    config: ConfigDependency,
    admin_service: AdminServiceDependency,
) -> ApiEnvelope[HealthResponse]:
    """Return API readiness and sanitized foundational runtime configuration."""

    database_status = admin_service.database_status()
    return ApiEnvelope(
        data=HealthResponse(
            status="ready",
            service="api",
            environment=config.environment,
            data_root=str(config.data_root),
            model_provider=config.model_provider,
            database_current_version=database_status.current_version,
            storage_ready=admin_service.storage_ready(),
        ),
        meta=ResponseMeta(trace_id=str(request.state.trace_id)),
    )
