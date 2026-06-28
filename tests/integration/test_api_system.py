"""Integration tests for foundational API behavior."""

import json
from pathlib import Path

from equity_core.config import AppConfig
from equity_infra.sqlite import SQLiteMigrator
from fastapi import Request

from equity_api.main import create_app
from equity_api.routers.system import get_system_health
from equity_api.services.admin import AdminService

MIGRATIONS_PATH = Path("migrations/sqlite")


def request_with_trace_id(trace_id: str) -> Request:
    """Create a minimal request object with trace state for direct route tests."""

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


def test_system_health_returns_enveloped_ready_state(tmp_path: Path) -> None:
    """The API health endpoint returns readiness and sanitized runtime state."""

    database_path = tmp_path / "equity-ai.sqlite3"
    SQLiteMigrator(database_path=database_path, migrations_path=MIGRATIONS_PATH).apply_all()
    config = AppConfig(
        environment="test",
        data_root=tmp_path / "data",
        database_path=database_path,
        migrations_path=MIGRATIONS_PATH,
        model_provider="disabled",
    )
    response = get_system_health(
        request_with_trace_id("trace-health"),
        config,
        AdminService(config),
    )

    assert response.data.model_dump() == {
        "status": "ready",
        "service": "api",
        "environment": "test",
        "data_root": str(tmp_path / "data"),
        "model_provider": "disabled",
        "database_current_version": "0005",
        "storage_ready": True,
    }
    assert response.meta.trace_id == "trace-health"


def test_openapi_includes_sprint_3_operations() -> None:
    """The FastAPI app publishes the Sprint 3 API shell operations."""

    schema = create_app(AppConfig(environment="test")).openapi()

    expected_operations = {
        "/api/v1/system/health": "get_system_health",
        "/api/v1/admin/config": "get_admin_config",
        "/api/v1/admin/database": "get_admin_database_status",
        "/api/v1/admin/models": "get_admin_model_status",
    }
    for path, operation_id in expected_operations.items():
        assert schema["paths"][path]["get"]["operationId"] == operation_id


def test_committed_openapi_artifact_matches_application_schema() -> None:
    """The committed OpenAPI artifact matches the generated application schema."""

    schema = create_app(AppConfig(environment="test")).openapi()
    artifact = json.loads(Path("docs/api/openapi.json").read_text(encoding="utf-8"))

    assert artifact == schema
