"""Request trace middleware."""

from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import Request, Response

TRACE_ID_HEADER = "X-Trace-Id"


async def trace_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Attach a stable trace identifier to request state and response headers."""

    incoming_trace_id = request.headers.get(TRACE_ID_HEADER)
    trace_id = incoming_trace_id.strip() if incoming_trace_id else uuid4().hex
    request.state.trace_id = trace_id
    response = await call_next(request)
    response.headers[TRACE_ID_HEADER] = trace_id
    return response
