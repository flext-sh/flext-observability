"""Real logging consumers and snapshot-restored runtime fixtures.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import io
from collections.abc import Iterator

import pytest

import flext_observability
import tests
from tests import p, t


class TestsObservabilityLoggingFixtures:
    """Provide actual streams and retain the caller's logging composition."""

    class Capture:
        """An application receiver that writes the source event message."""

        def __init__(self) -> None:
            """Initialize an empty receiver with its own writable stream."""
            self.records: list[p.LoggingRecord] = []
            self.stream = io.StringIO()
            self.failure: BaseException | None = None

        def __call__(self, event: p.LoggingRecord) -> None:
            """Deliver to the selected stream, retaining native write failure.

            Raises:
                ValueError: The selected stream is closed or otherwise unwritable.

            """
            try:
                self.stream.write(event.message + "\n")
            except ValueError as error:
                self.failure = error
                raise
            self.records.append(event)

    @pytest.fixture
    @staticmethod
    def logging_streams() -> Iterator[t.LoggingStreams]:
        """Keep real output streams alive until the composition is restored.

        Yields:
            The structured and console streams owned by this fixture.

        """
        with io.StringIO() as structured, io.StringIO() as console:
            yield structured, console

    @pytest.fixture
    @staticmethod
    def logging_runtime(
        logging_streams: t.LoggingStreams,
    ) -> Iterator[p.StructlogOptions]:
        """Restore the captured provider/options/context, never fixed defaults.

        Yields:
            The options installed for the duration of the test.

        """
        original_settings = tests.u.logging_settings()
        original_options = tests.u.logging_options()
        original_context = (
            flext_observability.FlextObservability.correlation_id(),
            flext_observability.FlextObservability.trace_id(),
            flext_observability.FlextObservability.span_id(),
        )
        structured, console = logging_streams
        options = tests.m.StructlogOptions(
            handlers=(
                tests.u.create_logging_handler(stream=structured),
                tests.u.create_logging_handler(stream=console, console_renderer=True),
            ),
            async_logging=False,
            cache_logger_on_first_use=True,
        )
        selected = tests.u.resolve_logging_settings(
            runtime_settings=original_settings,
            log_level=tests.c.LogLevel.DEBUG,
            debug=False,
            trace=True,
        )
        try:
            tests.u.configure_structlog(settings=options, runtime_settings=selected)
            yield options
        finally:
            tests.u.configure_structlog(
                settings=original_options,
                runtime_settings=original_settings,
            )
            flext_observability.FlextObservability.update_correlation_id(original_context[0])
            flext_observability.FlextObservability.update_trace_id(original_context[1])
            flext_observability.FlextObservability.update_span_id(original_context[2])
            for handler in options.handlers:
                handler.close()
