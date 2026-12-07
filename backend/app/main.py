import logging
from collections.abc import Mapping
from contextlib import asynccontextmanager
from typing import Any

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.api.auth import router as auth_router
from app.api.detection_logs import router as detection_logs_router
from app.api.locations import router as locations_router
from app.api.nlp import router as nlp_router
from app.api.reports import router as reports_router
from app.auth.rate_limit import FailedLoginLimiter
from app.config import Settings
from app.database import Database, DatabaseNotConfigured

logger = logging.getLogger(__name__)


def _error_payload(
    code: str, message: str, details: list[dict[str, str]] | None = None
) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or [],
        }
    }


async def request_validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = []
    for error in exc.errors()[:50]:
        location = ".".join(str(part) for part in error.get("loc", ()))
        details.append({"field": location or "request", "message": "Invalid value."})
    return JSONResponse(
        status_code=400,
        content=_error_payload("VALIDATION_ERROR", "The request contains invalid data.", details),
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    errors: Mapping[int, tuple[str, str]] = {
        400: ("VALIDATION_ERROR", "The request contains invalid data."),
        401: ("UNAUTHENTICATED", "Authentication is required."),
        403: ("FORBIDDEN", "You are not allowed to perform this action."),
        404: ("NOT_FOUND", "Resource not found."),
        409: ("CONFLICT", "The request conflicts with the current resource state."),
        422: ("BUSINESS_RULE_VIOLATION", "The request violates a business rule."),
        429: ("RATE_LIMITED", "Too many requests."),
    }
    code, message = errors.get(
        exc.status_code, ("HTTP_ERROR", "The request could not be completed.")
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=_error_payload(code, message),
        headers=exc.headers,
    )


class SanitizedUnhandledErrorMiddleware:
    """Return a generic error and keep exception details out of server logs."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False
        response_complete = False

        async def track_response_start(message: Message) -> None:
            nonlocal response_started, response_complete
            if message["type"] == "http.response.start":
                response_started = True
            elif message["type"] == "http.response.body" and not message.get("more_body", False):
                response_complete = True
            await send(message)

        try:
            await self.app(scope, receive, track_response_start)
        except Exception:
            logger.error("Unhandled application error")
            if response_started:
                if not response_complete:
                    try:
                        await send({"type": "http.response.body", "body": b"", "more_body": False})
                    except Exception:
                        pass
                return

            response = JSONResponse(
                status_code=500,
                content=_error_payload("INTERNAL_ERROR", "An unexpected error occurred."),
            )
            await response(scope, receive, send)


def create_app(settings: Settings | None = None) -> FastAPI:
    configured = settings or Settings()
    database = Database(configured)

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        try:
            yield
        finally:
            application.state.nlp_http_client.close()
            database.dispose()

    application = FastAPI(
        title=configured.app_name,
        description="Intelligent Campus Facility Reporting System",
        version=configured.app_version,
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        debug=False,
        lifespan=lifespan,
    )
    application.state.database = database
    application.state.nlp_http_client = httpx.Client(
        timeout=httpx.Timeout(configured.nlp_service_timeout_seconds)
    )
    application.state.environment = configured.app_env
    application.state.settings = configured
    application.state.failed_login_limiter = FailedLoginLimiter(
        configured.auth_login_rate_limit, configured.auth_login_rate_window_seconds
    )
    application.add_middleware(SanitizedUnhandledErrorMiddleware)
    application.add_exception_handler(RequestValidationError, request_validation_handler)
    application.add_exception_handler(StarletteHTTPException, http_exception_handler)
    application.include_router(auth_router)
    application.include_router(reports_router)
    application.include_router(locations_router)
    application.include_router(nlp_router)
    application.include_router(detection_logs_router)

    def custom_openapi() -> dict[str, Any]:
        if application.openapi_schema:
            return application.openapi_schema
        schema = get_openapi(
            title=configured.app_name,
            version=configured.app_version,
            description="Intelligent Campus Facility Reporting System",
            routes=application.routes,
        )
        # RequestValidationError is normalized to HTTP 400 by the shared handler.
        # FastAPI's default 422 response is therefore inaccurate for these routes.
        for path in (
            "/api/v1/reports",
            "/api/v1/reports/{id}",
            "/api/v1/reports/{id}/history",
            "/api/v1/reports/duplicate-check",
            "/api/v1/detection-logs",
            "/api/v1/locations",
            "/api/v1/locations/{id}",
        ):
            for operation in schema["paths"].get(path, {}).values():
                if isinstance(operation, dict) and "responses" in operation:
                    operation["responses"].pop("422", None)
        application.openapi_schema = schema
        return schema

    application.openapi = custom_openapi

    @application.get(
        "/api/health",
        tags=["Health"],
        responses={503: {"description": "Database is not configured or unavailable."}},
    )
    def health_check() -> JSONResponse:
        try:
            database_status = database.check_ready()
        except DatabaseNotConfigured:
            database_status = "not_configured"
        healthy = database_status == "connected"
        return JSONResponse(
            status_code=200 if healthy else 503,
            content={
                "status": "healthy" if healthy else "unhealthy",
                "version": configured.app_version,
                "database": database_status,
            },
        )

    return application


app = create_app()
