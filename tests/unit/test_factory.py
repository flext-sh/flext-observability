"""Behavioral tests for the FlextObservability facade creation contract.

These tests assert observable public behavior only: the ``r[T]`` outcome of the
facade's fallible creation methods, the public model fields of the produced
entities, and the error messages returned on invalid input. No private
attributes, no internal-collaborator spying, no environment manipulation of
the unit under test.

The ``FlextObservabilityMasterFactory`` class was retired; the canonical
creation surface is now the ``FlextObservability`` facade itself
(``flext_metric`` / ``flext_alert`` / ``flext_log_entry`` / ``flext_trace`` /
``flext_health_check``), constructed with an optional container.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from datetime import datetime

from flext_core import FlextContainer

import tests
from flext_observability import FlextObservability
from tests import p


class TestsFlextObservabilityFactory:
    """Behavioral contract tests for the observability facade creation API."""

    # -- construction / container contract ---------------------------------

    @staticmethod
    def test_container_passed_at_construction_is_exposed() -> None:
        """The container supplied at construction is the one the facade exposes."""
        container = FlextContainer()
        facade = FlextObservability(container)
        tests.tm.ok(facade.container is container)

    @staticmethod
    def test_facade_constructs_with_default_container() -> None:
        """Constructing without a container still yields a usable facade."""
        facade = FlextObservability()
        tests.tm.that(facade.container, none=False)

    # -- metric ------------------------------------------------------------

    @staticmethod
    def test_flext_metric_returns_metric_with_public_fields() -> None:
        """A valid metric request succeeds and echoes name, value and unit."""
        result = FlextObservability().flext_metric(
            "test_metric", 42.5, tests.c.MetricType.GAUGE
        )
        tests.tm.ok(result.success)
        metric = result.value
        tests.tm.that(metric.name, eq="test_metric")
        tests.tm.that(abs(metric.value - 42.5), lt=1e-9)
        tests.tm.that(metric.unit, eq=tests.c.MetricType.GAUGE)

    @staticmethod
    def test_flext_metric_defaults_unit_to_count() -> None:
        """Omitting the unit produces the canonical default unit."""
        result = FlextObservability().flext_metric("cpu_usage", 85.2)
        tests.tm.ok(result.success)
        metric = result.value
        tests.tm.that(metric.name, eq="cpu_usage")
        tests.tm.that(abs(metric.value - 85.2), lt=1e-9)
        tests.tm.that(metric.unit, eq=tests.c.Aggregation.COUNT)

    @staticmethod
    def test_flext_metric_empty_name_fails_with_message() -> None:
        """An empty metric name is rejected as a failure result, not a raise."""
        result = FlextObservability().flext_metric("", 10.0)
        tests.tm.ok(result.failure)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="must be non-empty string")

    @staticmethod
    def test_flext_metric_repeatable_with_distinct_identity() -> None:
        """Repeating a metric request yields equal fields but distinct identity."""
        facade = FlextObservability()
        first = facade.flext_metric("cpu", 50.0).value
        second = facade.flext_metric("cpu", 50.0).value
        tests.tm.that(first.name, eq=second.name)
        tests.tm.that(abs(first.value - second.value), lt=1e-9)
        tests.tm.ok(first.unique_id != second.unique_id)

    # -- log ---------------------------------------------------------------

    @staticmethod
    def test_flext_log_entry_creates_entry_with_message() -> None:
        """A valid log message produces a log entry echoing the message."""
        result = FlextObservability().flext_log_entry("hello world")
        tests.tm.ok(result.success)
        tests.tm.that(result.value.message, eq="hello world")

    @staticmethod
    def test_flext_log_entry_empty_message_fails_with_message() -> None:
        """An empty log message is rejected before model construction."""
        result = FlextObservability().flext_log_entry("")
        tests.tm.ok(result.failure)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="Log message cannot be empty")

    # -- alert -------------------------------------------------------------

    @staticmethod
    def test_flext_alert_builds_alert_with_explicit_title() -> None:
        """``flext_alert`` keeps the explicit title, message and severity."""
        result = FlextObservability().flext_alert(
            title="Alert: monitoring",
            message="Critical error detected",
            severity="critical",
        )
        tests.tm.ok(result.success)
        alert = result.value
        tests.tm.that(alert.title, eq="Alert: monitoring")
        tests.tm.that(alert.message, eq="Critical error detected")
        tests.tm.that(alert.severity, eq="critical")

    # -- trace -------------------------------------------------------------

    @staticmethod
    def test_flext_trace_returns_named_trace_with_id() -> None:
        """A trace request succeeds with the operation name and a non-empty id."""
        result = FlextObservability().flext_trace("user_authentication")
        tests.tm.ok(result.success)
        trace = result.value
        tests.tm.that(trace.name, eq="user_authentication")
        tests.tm.that(trace.trace_id, ne="")

    @staticmethod
    def test_flext_trace_preserves_explicit_trace_id() -> None:
        """An explicit trace_id is preserved on the produced trace."""
        result = FlextObservability().flext_trace("api_request", trace_id="trace-123")
        tests.tm.ok(result.success)
        trace = result.value
        tests.tm.that(trace.name, eq="api_request")
        tests.tm.that(trace.trace_id, eq="trace-123")

    @staticmethod
    def test_flext_trace_empty_name_fails_with_message() -> None:
        """An empty trace name is rejected as a failure result."""
        result = FlextObservability().flext_trace("")
        tests.tm.ok(result.failure)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="must be non-empty string")

    # -- health ------------------------------------------------------------

    @staticmethod
    def test_flext_health_check_returns_component_status() -> None:
        """A health check request succeeds with the component and status."""
        result = FlextObservability().flext_health_check(
            "database",
            tests.c.Observability.HealthStatus.HEALTHY,
        )
        tests.tm.ok(result.success)
        health = result.value
        tests.tm.that(health.component, eq="database")
        tests.tm.that(health.status, eq="healthy")

    @staticmethod
    def test_flext_health_check_empty_component_fails_with_message() -> None:
        """An empty component name is rejected as a failure result."""
        result = FlextObservability().flext_health_check("")
        tests.tm.ok(result.failure)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="Component name cannot be empty")

    # -- cross-entity invariants -------------------------------------------

    @staticmethod
    def test_created_metric_exposes_datetime_creation_timestamp() -> None:
        """A successfully created metric exposes a datetime ``created_at``."""
        result: p.Result[FlextObservability.Metric] = FlextObservability().flext_metric(
            "request_count",
            100.0,
            tests.c.MetricType.COUNTER,
        )
        tests.tm.ok(result.success)
        created_at = result.value.model_dump()["created_at"]
        tests.tm.that(created_at, is_=datetime)

    @staticmethod
    def test_invalid_metric_input_returns_failure_with_expected_message() -> None:
        """An invalid metric request surfaces a descriptive failure result."""
        result: p.Result[FlextObservability.Metric] = FlextObservability().flext_metric(
            "",
            10.0,
        )
        tests.tm.ok(result.failure)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="must be non-empty string")
