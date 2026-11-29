"""Compose the HTTP service with explicit storage and safe public errors."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.middleware.base import RequestResponseEndpoint

from app.api.health import router as health_router
from app.api.research import router as research_router
from app.contracts.runtime import ErrorCode
from app.config.application import load_settings
from app.runtime.errors import RuntimeFailure
from app.tools.web import WebError
from app.workflows.research import ResearchService, create_research_service

logger = logging.getLogger("agent.application")


def create_app(*, research_service: ResearchService | None = None) -> FastAPI:
    """Compose adapters; open storage only during explicit configured startup.

    Bind to loopback by default. Before exposing this single-operator service,
    deploy authentication, authorization and request limits at your perimeter.
    """

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        selected = research_service
        if selected is None and (root := os.environ.get("AGENT_STATE_ROOT")):
            try:
                selected = create_research_service(
                    Path(root),
                    fixture=os.environ.get("AGENT_FIXTURE") == "1",
                    settings=(
                        load_settings(Path(os.environ["AGENT_CONFIG"]))
                        if os.environ.get("AGENT_CONFIG")
                        and os.environ.get("AGENT_FIXTURE") != "1"
                        else None
                    ),
                )
            except ValueError, OSError, RuntimeFailure:
                application.state.startup_failed = True
                logger.error(
                    '{"event":"startup_failed","code":"invalid_configuration"}'
                )
        application.state.research_service = selected
        try:
            yield
        finally:
            if selected is not None:
                await selected.aclose()

    application = FastAPI(title="Agentic Project", version="0.1.0", lifespan=lifespan)
    application.state.research_service = research_service
    application.state.startup_failed = False

    @application.middleware("http")
    async def trace(request: Request, call_next: RequestResponseEndpoint) -> Response:
        """Emit safe event categories and a generated request correlation ID."""
        request.state.trace_id = str(uuid4())
        response = await call_next(request)
        response.headers["X-Trace-ID"] = request.state.trace_id
        logger.info(
            '{"event":"http_complete","trace_id":"%s","status":%d}',
            request.state.trace_id,
            response.status_code,
        )
        return response

    def error(request: Request, code: str, status: int) -> JSONResponse:
        return JSONResponse(
            {
                "error": {
                    "code": code,
                    "trace_id": getattr(request.state, "trace_id", str(uuid4())),
                }
            },
            status_code=status,
        )

    @application.exception_handler(RequestValidationError)
    async def invalid_request(
        request: Request, exception: RequestValidationError
    ) -> JSONResponse:
        """Omit request bodies and raw Pydantic input from public validation errors."""
        return error(request, "invalid_request", 422)

    @application.exception_handler(HTTPException)
    async def http_failure(request: Request, exception: HTTPException) -> JSONResponse:
        """Return a fixed code instead of reflecting arbitrary exception details."""
        code = "not_configured" if exception.status_code == 503 else "http_error"
        return error(request, code, exception.status_code)

    @application.exception_handler(RuntimeFailure)
    async def runtime_failure(
        request: Request, exception: RuntimeFailure
    ) -> JSONResponse:
        """Translate stable execution categories to a safe HTTP boundary."""
        status = 404 if exception.code == ErrorCode.NOT_FOUND else 409
        if exception.code == ErrorCode.STORAGE_UNAVAILABLE:
            status = 503
        return error(request, exception.code.value, status)

    @application.exception_handler(ValueError)
    @application.exception_handler(WebError)
    async def rejected(request: Request, exception: Exception) -> JSONResponse:
        """Reject unsafe configuration or input without echoing a URL or secret."""
        return error(request, "invalid_request", 422)

    @application.exception_handler(FileNotFoundError)
    async def missing_artifact(
        request: Request, exception: FileNotFoundError
    ) -> JSONResponse:
        """An absent artifact is a safe not-found result, without its path."""
        return error(request, "not_found", 404)

    @application.exception_handler(OSError)
    async def storage_failure(request: Request, exception: OSError) -> JSONResponse:
        """Hide filesystem paths and system exception details."""
        return error(request, "storage_unavailable", 503)

    application.include_router(health_router)
    application.include_router(research_router)
    return application


app = create_app()
