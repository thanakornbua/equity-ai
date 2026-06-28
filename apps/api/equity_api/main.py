"""Application factory for the Equity-AI FastAPI service."""

from equity_core.config import AppConfig, load_config
from equity_core.logging import configure_logging
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from equity_api.dependencies.config import get_config
from equity_api.errors import ApiException
from equity_api.exception_handlers import (
    api_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from equity_api.middleware.trace import trace_middleware
from equity_api.routers.admin import router as admin_router
from equity_api.routers.companies import router as companies_router
from equity_api.routers.filings import router as filings_router
from equity_api.routers.system import router as system_router
from equity_api.routers.xbrl import router as xbrl_router


def create_app(config: AppConfig | None = None) -> FastAPI:
    """Create a configured FastAPI application instance."""

    active_config = config or load_config()
    configure_logging(active_config, service_name="api")

    app = FastAPI(
        title="Equity-AI API",
        version="0.1.0",
        summary="Local-first investment research operating system API.",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/api/v1/openapi.json",
    )
    app.dependency_overrides[get_config] = lambda: active_config
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.middleware("http")(trace_middleware)
    app.add_exception_handler(ApiException, api_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.include_router(system_router, prefix="/api/v1")
    app.include_router(admin_router, prefix="/api/v1")
    app.include_router(companies_router, prefix="/api/v1")
    app.include_router(filings_router, prefix="/api/v1")
    app.include_router(xbrl_router, prefix="/api/v1")
    return app


app = create_app()
