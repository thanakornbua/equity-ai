"""FastAPI exception handlers for structured API errors."""

from http import HTTPStatus

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger

from equity_api.dto.envelope import ApiError, ErrorEnvelope, ResponseMeta
from equity_api.errors import ApiException


def request_trace_id(request: Request) -> str:
    """Return the request trace id, generating a fallback when middleware did not run."""

    trace_id = getattr(request.state, "trace_id", None)
    return str(trace_id) if trace_id else "unavailable"


def build_error_response(
    *,
    request: Request,
    status_code: int,
    code: str,
    message: str,
    detail: dict[str, object] | None = None,
    retryable: bool = False,
) -> JSONResponse:
    """Build a standard JSON error response."""

    trace_id = request_trace_id(request)
    envelope = ErrorEnvelope(
        meta=ResponseMeta(trace_id=trace_id),
        errors=[
            ApiError(
                code=code,
                message=message,
                detail=detail,
                trace_id=trace_id,
                retryable=retryable,
            )
        ],
    )
    return JSONResponse(
        status_code=status_code,
        content=envelope.model_dump(mode="json"),
        headers={"X-Trace-Id": trace_id},
    )


async def api_exception_handler(request: Request, exc: ApiException) -> JSONResponse:
    """Map application API exceptions to structured responses."""

    logger.warning(
        "api exception",
        code=exc.code,
        status_code=exc.status_code,
        trace_id=request_trace_id(request),
    )
    return build_error_response(
        request=request,
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        detail=exc.detail,
        retryable=exc.retryable,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Map request validation errors to structured responses."""

    errors = [
        {
            "location": [str(part) for part in error["loc"]],
            "message": str(error["msg"]),
            "type": str(error["type"]),
        }
        for error in exc.errors()
    ]
    logger.info("request validation failed", trace_id=request_trace_id(request), errors=errors)
    return build_error_response(
        request=request,
        status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        code="request.validation_failed",
        message="Request validation failed.",
        detail={"errors": errors},
        retryable=False,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Map unhandled exceptions to structured internal error responses."""

    logger.exception("unhandled api exception", trace_id=request_trace_id(request), error=str(exc))
    return build_error_response(
        request=request,
        status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
        code="internal.unhandled_error",
        message="An internal error occurred.",
        retryable=False,
    )
