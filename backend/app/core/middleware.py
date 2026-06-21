import time
import uuid
import logging
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.exceptions import AppError

logger = logging.getLogger("academicode")


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Injects a correlation ID on every request for log tracing."""

    async def dispatch(self, request: Request, call_next) -> Response:
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Structured request/response logging with latency."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        correlation_id = getattr(request.state, "correlation_id", "-")
        response = await call_next(request)
        duration_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            "http_request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
                "correlation_id": correlation_id,
            },
        )
        return response


class AppErrorMiddleware(BaseHTTPMiddleware):
    """Convert AppError subclasses to structured JSON responses."""

    async def dispatch(self, request: Request, call_next) -> Response:
        try:
            return await call_next(request)
        except AppError as exc:
            correlation_id = getattr(request.state, "correlation_id", "-")
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "code": exc.__class__.__name__,
                    "message": exc.message,
                    "correlation_id": correlation_id,
                },
            )
        except Exception as exc:
            correlation_id = getattr(request.state, "correlation_id", "-")
            logger.exception("Unhandled exception", extra={"correlation_id": correlation_id})
            return JSONResponse(
                status_code=500,
                content={
                    "code": "InternalServerError",
                    "message": "An unexpected error occurred",
                    "correlation_id": correlation_id,
                },
            )
