"""FastAPI app factory."""

from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging, get_logger, log_event
from app.infra.clients import close_infra_clients

_logger = get_logger(__name__)


@asynccontextmanager
async def app_lifespan(_: FastAPI):
    """Application lifespan hooks for infra resource cleanup."""
    try:
        yield
    finally:
        close_infra_clients()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    configure_logging()
    application = FastAPI(title=settings.app_name, lifespan=app_lifespan)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.middleware("http")
    async def correlation_and_access_log_middleware(request: Request, call_next):
        """Attach correlation ID and emit structured access logs."""
        correlation_id = request.headers.get("x-correlation-id") or str(uuid4())
        request.state.correlation_id = correlation_id
        start = perf_counter()
        response = await call_next(request)
        duration_ms = round((perf_counter() - start) * 1000, 3)
        response.headers["X-Correlation-ID"] = correlation_id
        log_event(
            _logger,
            level=20,
            event="request_completed",
            correlation_id=correlation_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )
        return response

    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
