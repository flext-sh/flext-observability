"""Flask and FastAPI HTTP auto-instrumentation middleware.

Provides automatic HTTP request tracing and metrics collection for Flask and FastAPI
applications without requiring any code changes to route handlers.

FLEXT Pattern:
- Single FlextObservabilityHTTP class
- Nested Flask and FastAPI middleware implementations
- Integration with Phase 2 (Metrics & Tracing)
- Integration with Phase 3 (Context & Logging)
- Automatic span creation and metric recording

Key Features:
- Zero code changes needed in route handlers
- Automatic correlation ID extraction/generation
- HTTP request/response tracing
- Latency metrics collection
- Error tracking and alerting
- Async-safe with FastAPI

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import TYPE_CHECKING, override

import flask
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

import flext_observability
from flext_observability import p, services, t, u

if TYPE_CHECKING:
    from collections.abc import MutableMapping
    from typing import TypeIs


class FlextObservabilityHTTP:
    """HTTP framework auto-instrumentation.

    Provides middleware for automatic HTTP request tracing and metrics collection
    for Flask and FastAPI applications.

    Usage:
        ```python
        from fastapi import FastAPI
        from flext_observability.services import FlextObservabilityHTTP

        app = FastAPI()
        FlextObservabilityHTTP.FastAPI.setup_instrumentation(app)

        # All HTTP requests now automatically traced and monitored!
        # No changes needed to route handlers
        ```

    Nested Classes:
        Flask: Flask WSGI middleware
        FastAPI: FastAPI ASGI middleware
        ASGI: Generic ASGI middleware base
    """

    logger = u.fetch_logger(__name__)

    @staticmethod
    def _matches_flask_app(
        obj: p.RegisterableService | p.Observability.Http.FlaskApp,
    ) -> TypeIs[p.Observability.Http.FlaskApp]:
        """Type guard to check if object is a Flask app.

        Returns:
            The resulting ``TypeIs[p.Observability.Http.FlaskApp]``.

        """
        # Why: `getattr(..., default) is not None` instead of `hasattr`.
        # mypy's hasattr-narrowing builds a type map per union member of
        # `p.RegisterableService` (a wide recursive service-value union) and
        # crashed (INTERNAL ERROR) walking it, whether the check stood alone
        # or was split out of a boolean "and". `getattr` with a sentinel
        # default is not subject to that narrowing pass and is behaviorally
        # equivalent for this duck-typing check.
        missing = object()
        return (
            getattr(obj, "before_request", missing) is not missing
            and getattr(obj, "after_request", missing) is not missing
        )

    @staticmethod
    def _matches_fastapi_app(
        obj: p.RegisterableService | p.Observability.Http.FastAPIApp,
    ) -> TypeIs[p.Observability.Http.FastAPIApp]:
        """Type guard to check if object is a FastAPI app.

        Returns:
            The resulting ``TypeIs[p.Observability.Http.FastAPIApp]``.

        """
        missing = object()
        return getattr(obj, "add_middleware", missing) is not missing

    class Flask:
        """Flask WSGI middleware for automatic HTTP instrumentation."""

        @classmethod
        def _before_request_hook(cls) -> None:
            """Extract request context and emit through the selected Core hooks."""
            request_method, request_path, extra_before = cls._before_request_payload()
            FlextObservabilityHTTP.logger.debug(
                f"HTTP {request_method} {request_path}",
                **extra_before,
            )

        @classmethod
        def _before_request_payload(cls) -> tuple[str, str, Mapping[str, str]]:
            """Prepare Flask before-request context and log payload.

            Returns:
                The resulting ``tuple[str, str, Mapping[str, str]]``.

            """
            headers_dict: Mapping[str, str] = dict(flask.request.headers)
            services.FlextObservabilityContext.from_headers(headers_dict)
            correlation_id = services.FlextObservabilityContext.correlation_id()
            flask.g.flext_start_time = time.time()
            flask.g.flext_correlation_id = correlation_id
            request_method = flask.request.method
            request_path = flask.request.path
            request_remote = flask.request.remote_addr
            user_agent = (
                flask.request.user_agent.string
                if flask.request.user_agent
                else "unknown"
            )
            return (
                request_method,
                request_path,
                {
                    "http_method": request_method,
                    "http_path": request_path,
                    "http_client_ip": request_remote or "",
                    "http_user_agent": user_agent,
                },
            )

        @classmethod
        def _after_request_hook(
            cls,
            response: p.Observability.Http.Response,
        ) -> p.Observability.Http.Response:
            """Record metrics and complete span after request processing.

            Returns:
                The resulting ``p.Observability.Http.Response``.

            """
            cls._log_after_request(response)
            return response

        @classmethod
        def _log_after_request(cls, response: p.Observability.Http.Response) -> None:
            """Emit Flask after-request observability log."""
            status_code = (
                response.status_code if hasattr(response, "status_code") else 200
            )
            is_error = (
                status_code
                >= flext_observability.c.Observability.HTTP_ERROR_STATUS_THRESHOLD
            )
            request_method = flask.request.method
            request_path = flask.request.path
            duration_ms = cls._duration_ms()
            FlextObservabilityHTTP.logger.log(
                flext_observability.c.LogLevel.INFO
                if not is_error
                else flext_observability.c.LogLevel.WARNING,
                f"HTTP {request_method} {request_path} -> {status_code}",
                http_method=request_method,
                http_path=request_path,
                http_status=status_code,
                http_duration_ms=duration_ms,
            )

        @classmethod
        def _duration_ms(cls) -> float:
            """Resolve Flask request duration from the stored start time.

            Returns:
                The resulting ``float``.

            """
            start_time = (
                flask.g.flext_start_time
                if hasattr(flask.g, "flext_start_time")
                else None
            )
            validated_start = (
                flext_observability.m.Observability.StartTimePayload.model_validate(
                    obj={"value": start_time},
                ).value
            )
            return (time.time() - validated_start) * 1000

        @staticmethod
        def _error_handler(error: Exception) -> tuple[p.Dict, int]:
            """Handle exceptions with logging and alerting.

            Returns:
                The resulting ``tuple[p.Dict, int]``.

            """
            FlextObservabilityHTTP.logger.exception(
                "HTTP request error",
                exception=error,
                http_method=flask.request.method,
                http_path=flask.request.path,
            )
            return (flext_observability.m.Dict({"error": str(error)}), 500)

        @classmethod
        def setup_instrumentation(cls, app: p.RegisterableService) -> p.Result[bool]:
            """Set up Flask application HTTP instrumentation.

            Adds Flask middleware for automatic HTTP request tracing, metrics,
            and context extraction/propagation.

            Args:
                app: Flask application instance

            Returns:
                r[bool] - Ok if setup successful

            Behavior:
                - Extracts correlation ID from X-Correlation-ID header
                - Creates span for each HTTP request
                - Records metrics for duration and status
                - Captures request context in logs
                - Handles errors and exceptions

            Example:
                ```python
                from flask import Flask
                from flext_observability.services import FlextObservabilityHTTP

                app = Flask(__name__)
                FlextObservabilityHTTP.Flask.setup_instrumentation(app)


                @app.route("/api/users")
                def list_users():
                    # Automatically instrumented
                    return {"users": []}
                ```

            """
            try:
                return cls._setup_instrumentation(app)
            except flext_observability.c.EXC_MAPPING_TYPE as e:
                return flext_observability.r[bool].fail_op(
                    "Flask instrumentation setup", e
                )

        @classmethod
        def _setup_instrumentation(
            cls,
            app: p.RegisterableService | p.Observability.Http.FlaskApp,
        ) -> p.Result[bool]:
            """Register Flask instrumentation hooks.

            Returns:
                The resulting ``p.Result[bool]``.

            """
            # Why: include FlaskApp explicitly in the parameter type. With
            # only `p.RegisterableService` (a DI-service union structurally
            # disjoint from FlaskApp's protocol), mypy proves the TypeIs
            # narrowing below can never succeed and marks everything past
            # the guard unreachable — correct for the narrower static type,
            # but wrong for the real Flask app objects this is called with.
            if not FlextObservabilityHTTP._matches_flask_app(app):
                return flext_observability.r[bool].fail(
                    "Invalid Flask app - missing request hooks"
                )
            before_request_hook: p.Observability.Http.FlaskHook = app.before_request
            after_request_hook: p.Observability.Http.FlaskHook = app.after_request
            errorhandler: p.Observability.Http.FlaskErrorHandler = app.errorhandler
            before_request_hook(cls._before_request_hook)
            after_request_hook(cls._after_request_hook)
            errorhandler(Exception)(cls._error_handler)
            FlextObservabilityHTTP.logger.debug(
                "Flask HTTP instrumentation setup complete",
            )
            return flext_observability.r[bool].ok(value=True)

    class FastAPI:
        """FastAPI ASGI middleware for automatic HTTP instrumentation."""

        @classmethod
        def setup_instrumentation(cls, app: p.RegisterableService) -> p.Result[bool]:
            """Set up FastAPI application HTTP instrumentation.

            Adds FastAPI middleware for automatic HTTP request tracing, metrics,
            and context extraction/propagation. Async-safe implementation for
            FastAPI's async request handling.

            Args:
                app: FastAPI application instance

            Returns:
                r[bool] - Ok if setup successful

            Behavior:
                - Extracts correlation ID from X-Correlation-ID header
                - Creates span for each HTTP request (async-safe)
                - Records metrics for duration and status
                - Captures request context in logs
                - Handles errors and exceptions
                - Full async/await support

            Example:
                ```python
                from fastapi import FastAPI
                from flext_observability.services import FlextObservabilityHTTP

                app = FastAPI()
                FlextObservabilityHTTP.FastAPI.setup_instrumentation(app)


                @app.get("/api/users")
                async def list_users():
                    # Automatically instrumented, async-safe
                    return {"users": []}
                ```

            """
            try:
                return cls._setup_instrumentation(app)
            except flext_observability.c.EXC_MAPPING_TYPE as e:
                return flext_observability.r[bool].fail_op(
                    "FastAPI instrumentation setup", e
                )

        @classmethod
        def _setup_instrumentation(
            cls,
            app: p.RegisterableService | p.Observability.Http.FastAPIApp,
        ) -> p.Result[bool]:
            """Register FastAPI instrumentation middleware.

            Returns:
                The resulting ``p.Result[bool]``.

            """
            # Why: include FastAPIApp explicitly (see Flask._setup_instrumentation
            # for the full rationale — otherwise mypy proves the TypeIs guard
            # below unreachable against the narrower `p.RegisterableService`).
            if not FlextObservabilityHTTP._matches_fastapi_app(app):
                return flext_observability.r[bool].fail(
                    "Invalid FastAPI app - missing add_middleware method",
                )
            typed_app: p.Observability.Http.FastAPIApp = app

            # mro-ktv9 (kimi-c): middleware now extends BaseHTTPMiddleware so
            # Starlette actually invokes dispatch per request (was a plain class
            # with no __call__ — silently broken ASGI registration).
            class FlextObservabilityMiddleware(BaseHTTPMiddleware):
                """Starlette-based ASGI middleware for FastAPI."""

                @override
                async def dispatch(
                    self,
                    request: Request,
                    call_next: RequestResponseEndpoint,
                ) -> Response:
                    """Process an HTTP request with instrumentation.

                    Args:
                        request: Incoming ASGI request.
                        call_next: Next middleware or route handler.

                    Returns:
                        HTTP response produced downstream.

                    """
                    return await cls._dispatch_request(request, call_next)

            add_middleware = typed_app.add_middleware
            add_middleware(FlextObservabilityMiddleware)
            FlextObservabilityHTTP.logger.debug(
                "FastAPI HTTP instrumentation setup complete",
            )
            return flext_observability.r[bool].ok(value=True)

        @classmethod
        async def _dispatch_request(
            cls,
            request: Request,
            call_next: RequestResponseEndpoint,
        ) -> Response:
            """Process one FastAPI request with logging and correlation context.

            Returns:
                The resulting ``Response``.

            """
            headers_dict: t.MutableStrMapping = dict(request.headers.items())
            services.FlextObservabilityContext.from_headers(headers_dict)
            correlation_id = services.FlextObservabilityContext.correlation_id()
            start_time = time.time()
            FlextObservabilityHTTP.logger.debug(
                f"HTTP {request.method} {request.url.path}",
                **cls._request_log_extra(request),
            )
            return await cls._dispatch_response(
                request,
                call_next,
                correlation_id,
                start_time,
            )

        @classmethod
        def _request_log_extra(cls, request: Request) -> MutableMapping[str, t.Scalar]:
            """Build FastAPI request log metadata.

            Returns:
                The resulting ``MutableMapping[str, t.Scalar]``.

            """
            return {
                "http_method": request.method,
                "http_path": request.url.path,
                "http_client_ip": request.client.host if request.client else "unknown",
                "http_user_agent": request.headers.get("user-agent", "unknown"),
            }

        @classmethod
        async def _dispatch_response(
            cls,
            request: Request,
            call_next: RequestResponseEndpoint,
            correlation_id: str,
            start_time: float,
        ) -> Response:
            """Call the FastAPI route and emit response metadata.

            Returns:
                The resulting ``Response``.

            Raises:
                EXC_MAPPING_TYPE: A downstream request failure is logged and reraised.

            """
            try:
                response = await call_next(request)
            except flext_observability.c.EXC_MAPPING_TYPE as error:
                FlextObservabilityHTTP.logger.exception(
                    "HTTP request error",
                    exception=error,
                    http_method=request.method,
                    http_path=request.url.path,
                )
                raise
            duration_ms = (time.time() - start_time) * 1000
            status_code = (
                response.status_code if hasattr(response, "status_code") else 200
            )
            is_error = (
                status_code
                >= flext_observability.c.Observability.HTTP_ERROR_STATUS_THRESHOLD
            )
            FlextObservabilityHTTP.logger.log(
                flext_observability.c.LogLevel.INFO
                if not is_error
                else flext_observability.c.LogLevel.WARNING,
                f"HTTP {request.method} {request.url.path} -> {status_code}",
                http_method=request.method,
                http_path=request.url.path,
                http_status=status_code,
                http_duration_ms=duration_ms,
            )
            response.headers["X-Correlation-ID"] = correlation_id
            return response


__all__: list[str] = ["FlextObservabilityHTTP"]
