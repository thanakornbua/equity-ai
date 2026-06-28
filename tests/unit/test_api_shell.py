"""Unit tests for API shell middleware, admin service, and errors."""

import asyncio
from http import HTTPStatus
from pathlib import Path

from equity_core.config import AppConfig
from equity_infra.sqlite import SQLiteMigrator
from fastapi import Request, Response

from equity_api.errors import ApiException
from equity_api.exception_handlers import api_exception_handler
from equity_api.middleware.trace import TRACE_ID_HEADER, trace_middleware
from equity_api.routers.admin import (
    get_admin_config,
    get_admin_database_status,
    get_admin_model_status,
)
from equity_api.services.admin import AdminService

MIGRATIONS_PATH = Path("migrations/sqlite")


def request_with_trace_id(trace_id: str = "trace-unit") -> Request:
    """Create a minimal request object with trace state."""

    request = Request(
        {
            "type": "http",
            "method": "GET",
            "path": "/",
            "headers": [],
        }
    )
    request.state.trace_id = trace_id
    return request


def test_admin_config_response_excludes_sensitive_operational_identity(tmp_path: Path) -> None:
    """Sanitized config does not expose SEC user agent or secrets."""

    service = AdminService(
        AppConfig(
            environment="test",
            data_root=tmp_path / "data",
            database_path=tmp_path / "equity-ai.sqlite3",
            sec_user_agent="Equity-AI sensitive identity@example.com",
        )
    )

    response = get_admin_config(request_with_trace_id(), service)

    assert "sec_user_agent" not in response.data.values
    assert response.meta.trace_id == "trace-unit"


def test_admin_database_status_reports_migration_version(tmp_path: Path) -> None:
    """Admin database endpoint reports the current migration version."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    service = AdminService(
        AppConfig(
            environment="test",
            data_root=tmp_path / "data",
            database_path=database_path,
            migrations_path=MIGRATIONS_PATH,
        )
    )

    response = get_admin_database_status(request_with_trace_id("trace-db"), service)

    assert response.data.current_version == "0005"
    assert response.data.applied_versions == ["0001", "0002", "0003", "0004", "0005"]
    assert response.meta.trace_id == "trace-db"


def test_admin_model_status_is_configuration_only(tmp_path: Path) -> None:
    """Model status reports configuration without initializing providers."""

    service = AdminService(
        AppConfig(
            environment="test",
            data_root=tmp_path / "data",
            database_path=tmp_path / "equity-ai.sqlite3",
            model_provider="llama_cpp",
            llamacpp_base_url="http://model.local:8080",
        )
    )

    response = get_admin_model_status(request_with_trace_id("trace-model"), service)

    assert response.data.provider == "llama_cpp"
    assert response.data.configured is True
    assert response.data.details["base_url"] == "http://model.local:8080"


def test_trace_middleware_reuses_incoming_trace_id() -> None:
    """Trace middleware propagates incoming trace IDs to response headers."""

    async def call_next(request: Request) -> Response:
        assert request.state.trace_id == "trace-incoming"
        return Response(status_code=HTTPStatus.NO_CONTENT)

    async def run() -> Response:
        request = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/",
                "headers": [(TRACE_ID_HEADER.lower().encode(), b"trace-incoming")],
            }
        )
        return await trace_middleware(request, call_next)

    response = asyncio.run(run())

    assert response.headers[TRACE_ID_HEADER] == "trace-incoming"


def test_api_exception_handler_returns_structured_error() -> None:
    """API exceptions map to the standard error envelope."""

    async def run() -> Response:
        return await api_exception_handler(
            request_with_trace_id("trace-error"),
            ApiException(
                code="admin.test_error",
                message="Test error.",
                status_code=HTTPStatus.CONFLICT,
                detail={"field": "value"},
                retryable=False,
            ),
        )

    response = asyncio.run(run())
    body = response.body.decode("utf-8")

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.headers[TRACE_ID_HEADER] == "trace-error"
    assert "admin.test_error" in body
