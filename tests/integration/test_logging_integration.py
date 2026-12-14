"""Real Core emission, native destinations and injected Observability capture.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

import flext_infra

import flext_observability
import tests
from tests import c, p
from tests.fixtures.logging import TestsObservabilityLoggingFixtures

if TYPE_CHECKING:
    from tests import t


@flext_infra.FlextInfraTestRunner.nodes.mark.usefixtures("test_runtime")
class TestsObservabilityLogging(TestsObservabilityLoggingFixtures):
    """Exercise the public composition with actual handlers and consumers."""

    def test_two_destinations_capture_once_and_remove_idempotently(
        self,
        logging_runtime: p.StructlogOptions,
        logging_streams: t.LoggingStreams,
    ) -> None:
        """Existing cached loggers observe live context and tuple replacement."""
        stage = flext_observability.FlextObservability.ContextStage()
        capture = self.Capture()
        unrelated = self.Capture()
        errors = tests.u.Observability.ErrorObserver(
            flext_observability.FlextObservability.Handler()
        )

        def application_stage(
            logger: p.OutputLogger,
            method_name: str,
            event_dict: p.LoggingEvent,
        ) -> p.LoggingEvent:
            _ = logger, method_name
            event_dict["application_event"] = event_dict[c.HandlerType.EVENT]
            return event_dict

        base = tests.m.StructlogOptions(
            handlers=logging_runtime.handlers,
            async_logging=logging_runtime.async_logging,
            cache_logger_on_first_use=logging_runtime.cache_logger_on_first_use,
            observers=(unrelated,),
            processing_stages=(application_stage,),
        )
        logger = tests.u.fetch_logger("observability.cached")
        tests.tm.ok(logger.info("warm cached logger"))
        selected = flext_observability.FlextObservability.compose_logging(
            base, context_stage=stage, capture=capture, errors=errors
        )
        selected = flext_observability.FlextObservability.compose_logging(
            selected, context_stage=stage, capture=capture, errors=errors
        )
        tests.u.configure_structlog(settings=selected)
        for correlation in ("first-operation", "second-operation"):
            flext_observability.FlextObservability.update_correlation_id(correlation)
            flext_observability.FlextObservability.update_trace_id(
                f"trace-{correlation}"
            )
            flext_observability.FlextObservability.update_span_id(f"span-{correlation}")
            tests.tm.ok(logger.warning(correlation))
        tests.tm.that(len(capture.records), eq=2)
        tests.tm.that(
            [record.context[c.ContextKey.CORRELATION_ID] for record in capture.records],
            eq=["first-operation", "second-operation"],
        )
        structured, console = logging_streams
        for record in capture.records:
            tests.tm.that(structured.getvalue(), has=record.message)
            tests.tm.that(console.getvalue(), has=record.message)
            tests.tm.that(record.context["trace_id"], eq=f"trace-{record.message}")
            tests.tm.that(record.context["span_id"], eq=f"span-{record.message}")
            tests.tm.that(record.context["application_event"], eq=record.message)
        disabled = flext_observability.FlextObservability.compose_logging(
            selected, context_stage=stage, capture=capture, errors=errors, enabled=False
        )
        disabled = flext_observability.FlextObservability.compose_logging(
            disabled, context_stage=stage, capture=capture, errors=errors, enabled=False
        )
        tests.u.configure_structlog(settings=disabled)
        tests.tm.ok(logger.warning("after removal"))
        tests.tm.that(len(capture.records), eq=2)
        tests.tm.that(len(unrelated.records), eq=3)
        tests.tm.that(unrelated.records[-1].message, eq="after removal")
        tests.tm.that(
            unrelated.records[-1].context["application_event"],
            eq="after removal",
        )
        tests.tm.ok(disabled.processing_stages[0] is application_stage)
        for actual, original in zip(disabled.handlers, base.handlers, strict=True):
            tests.tm.ok(actual is original)
        tests.tm.that(
            disabled.cache_logger_on_first_use, eq=base.cache_logger_on_first_use
        )
        tests.tm.that(disabled.async_logging, eq=base.async_logging)

    def test_enrichment_does_not_create_missing_context(
        self, logging_runtime: p.StructlogOptions
    ) -> None:
        """A missing operation context stays absent rather than becoming IDs."""
        capture = self.Capture()
        options = flext_observability.FlextObservability.compose_logging(
            logging_runtime,
            context_stage=flext_observability.FlextObservability.ContextStage(),
            capture=capture,
            errors=tests.u.Observability.ErrorObserver(
                flext_observability.FlextObservability.Handler()
            ),
        )
        tests.u.configure_structlog(settings=options)
        flext_observability.FlextObservability.clear_correlation_id()
        flext_observability.FlextObservability.clear_trace_id()
        flext_observability.FlextObservability.clear_span_id()
        tests.tm.ok(tests.u.log("without correlation"))
        for key in (c.ContextKey.CORRELATION_ID, "trace_id", "span_id"):
            tests.tm.fail(key in capture.records[-1].context)
        tests.tm.that(flext_observability.FlextObservability.correlation_id(), eq="")
        tests.tm.that(flext_observability.FlextObservability.trace_id(), eq="")
        tests.tm.that(flext_observability.FlextObservability.span_id(), eq="")

    def test_async_tasks_capture_their_own_live_context(
        self, logging_runtime: p.StructlogOptions
    ) -> None:
        """Task interleaving never borrows another task's correlation/span."""
        capture = self.Capture()
        options = flext_observability.FlextObservability.compose_logging(
            logging_runtime,
            context_stage=flext_observability.FlextObservability.ContextStage(),
            capture=capture,
            errors=tests.u.Observability.ErrorObserver(
                flext_observability.FlextObservability.Handler()
            ),
        )
        tests.u.configure_structlog(settings=options)
        parent_context = flext_observability.FlextObservability.correlation_id()
        logger = tests.u.fetch_logger("observability.async")

        async def exercise() -> None:
            first_ready = asyncio.Event()
            second_ready = asyncio.Event()

            async def emit(
                name: str, ready: t.LoggingBarrier, other: t.LoggingBarrier
            ) -> None:
                flext_observability.FlextObservability.update_correlation_id(name)
                flext_observability.FlextObservability.update_trace_id(f"trace-{name}")
                flext_observability.FlextObservability.update_span_id(f"span-{name}")
                ready.set()
                await other.wait()
                tests.tm.ok(
                    logger.warning(name, payload={"nested": [name, {"ok": True}]})
                )

            await asyncio.gather(
                emit("first", first_ready, second_ready),
                emit("second", second_ready, first_ready),
            )

        asyncio.run(exercise())
        tests.tm.that(len(capture.records), eq=2)
        for record in capture.records:
            tests.tm.that(
                record.context[c.ContextKey.CORRELATION_ID], eq=record.message
            )
            tests.tm.that(record.context["trace_id"], eq=f"trace-{record.message}")
            tests.tm.that(record.context["span_id"], eq=f"span-{record.message}")
            tests.tm.that(
                record.context["payload"],
                eq={"nested": [record.message, {"ok": True}]},
            )
        tests.tm.that(
            flext_observability.FlextObservability.correlation_id(), eq=parent_context
        )

    def test_original_exception_is_local_and_capture_is_sanitized(
        self,
        logging_runtime: p.StructlogOptions,
        logging_streams: t.LoggingStreams,
    ) -> None:
        """Typed capture retains the causal reference but serialization excludes it."""
        capture = self.Capture()
        handler = flext_observability.FlextObservability.Handler()
        errors = tests.u.Observability.ErrorObserver(handler)
        redacted_value = "private-capture-value"
        base = tests.m.StructlogOptions(
            handlers=logging_runtime.handlers,
            async_logging=logging_runtime.async_logging,
            cache_logger_on_first_use=logging_runtime.cache_logger_on_first_use,
            redacted_values=(redacted_value,),
        )
        options = flext_observability.FlextObservability.compose_logging(
            base,
            context_stage=flext_observability.FlextObservability.ContextStage(),
            capture=capture,
            errors=errors,
        )
        tests.u.configure_structlog(settings=options)
        flext_observability.FlextObservability.update_correlation_id(
            "captured-operation"
        )
        original = OSError(f"storage rejected {redacted_value}")
        tests.tm.ok(
            tests.u.error(
                "storage failure", exception=original, payload={"values": [1, 2]}
            )
        )
        record = capture.records[-1]
        tests.tm.ok(record.exception is original)
        tests.tm.that(
            record.context[c.ContextKey.CORRELATION_ID], eq="captured-operation"
        )
        tests.tm.that(record.context["payload"], eq={"values": [1, 2]})
        tests.tm.that(capture.stream.getvalue(), lacks=redacted_value)
        structured, _ = logging_streams
        tests.tm.that(structured.getvalue(), lacks=redacted_value)
        serialized = tests.u.Cli.JSON_MAPPING_ADAPTER.validate_json(
            structured.getvalue().splitlines()[-1]
        )
        tests.tm.fail("exception" in serialized)
        error = tests.m.Observability.ErrorEvent(
            error_type=type(original).__name__,
            message=tests.u.str_adapter().validate_python(
                record.context["exception_message"]
            ),
            severity=c.Observability.ErrorSeverity(record.level),
            correlation_id="captured-operation",
        ).calculate_fingerprint()
        tests.tm.that(handler.resolve_error_count(error.fingerprint), eq=1)
        before = handler.resolve_error_count(error.fingerprint)
        tests.tm.ok(
            tests.u.log("plain ERROR is not an exception", level=c.LogLevel.ERROR)
        )
        tests.tm.that(handler.resolve_error_count(error.fingerprint), eq=before)

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "correlation", ["", "captured-operation"]
    )
    @staticmethod
    def test_error_handler_preserves_explicit_snapshot_after_context_changes(
        logging_runtime: p.StructlogOptions,
        correlation: str,
    ) -> None:
        """Absent captured context is explicit and never replaced at consumption."""
        _ = logging_runtime
        handler = flext_observability.FlextObservability.Handler()
        flext_observability.FlextObservability.update_correlation_id("later-operation")
        event = tests.m.Observability.ErrorEvent(
            error_type="OSError",
            message="captured error",
            correlation_id=correlation,
        )
        recorded = tests.tm.ok(handler.record_error(event))
        tests.tm.that(recorded.correlation_id, eq=event.correlation_id)

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "business_failure", [False, True]
    )
    def test_capture_write_failure_is_not_swallowed(
        self, logging_runtime: p.StructlogOptions, *, business_failure: bool
    ) -> None:
        """Native capture failure stays visible without replacing a causal error."""
        capture = self.Capture()
        options = flext_observability.FlextObservability.compose_logging(
            logging_runtime,
            context_stage=flext_observability.FlextObservability.ContextStage(),
            capture=capture,
            errors=tests.u.Observability.ErrorObserver(
                flext_observability.FlextObservability.Handler()
            ),
        )
        tests.u.configure_structlog(settings=options)
        capture.stream.close()
        original = OSError("business operation failed")
        if business_failure:
            with flext_infra.FlextInfraTestRunner.nodes.raises(
                OSError, match="business operation failed"
            ) as business_caught:
                tests.u.error("failed operation", exception=original)
            tests.tm.ok(business_caught.value is original)
            tests.tm.ok(original.__context__ is capture.failure)
        else:
            with flext_infra.FlextInfraTestRunner.nodes.raises(
                ValueError, match="closed file"
            ) as capture_caught:
                tests.u.warning("selected capture is closed")
            tests.tm.ok(capture_caught.value is capture.failure)
        tests.tm.that(capture.failure, none=False)
        tests.tm.that(capture.records, eq=[])

    def test_http_logging_preserves_original_exception_and_core_result(
        self, logging_runtime: p.StructlogOptions
    ) -> None:
        """The actual HTTP logging consumer uses the same installed providers."""
        capture = self.Capture()
        options = flext_observability.FlextObservability.compose_logging(
            logging_runtime,
            context_stage=flext_observability.FlextObservability.ContextStage(),
            capture=capture,
            errors=tests.u.Observability.ErrorObserver(
                flext_observability.FlextObservability.Handler()
            ),
        )
        tests.u.configure_structlog(settings=options)
        original = OSError("HTTP transport failed")
        result = flext_observability.FlextObservability.HTTPX.log_http_error(
            "GET",
            "https://service.invalid/resource",
            is_async=False,
            duration_ms=3.5,
            error=original,
        )
        tests.tm.ok(result)
        tests.tm.ok(capture.records[-1].exception is original)
        tests.tm.that(capture.records[-1].context["http_method"], eq="GET")
