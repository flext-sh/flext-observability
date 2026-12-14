"""Behavioral tests for the flext-observability public API surface.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import flext_infra
from flext_core import FlextContainer

import flext_observability
import tests
from flext_observability import FlextObservability
from tests import c

flext_alert = FlextObservability.flext_alert
flext_health_check = FlextObservability.flext_health_check
flext_metric = FlextObservability.flext_metric
flext_trace = FlextObservability.flext_trace


class TestsFlextObservabilityInit:
    """Public contract of the observability factory API and package exports."""

    @staticmethod
    def test_version_is_non_empty_string() -> None:
        """__version__ is a non-empty version string."""
        tests.tm.that(flext_observability.__version__, is_=str)
        tests.tm.ok(bool(flext_observability.__version__))

    @staticmethod
    def test_version_info_is_tuple_with_at_least_three_parts() -> None:
        """__version_info__ exposes at least major/minor/patch."""
        minimum_semver_parts = 3
        tests.tm.that(flext_observability.__version_info__, is_=tuple)
        tests.tm.ok(len(flext_observability.__version_info__) >= minimum_semver_parts)

    @staticmethod
    def test_core_reexports_are_usable() -> None:
        """flext-core primitives are re-exported and usable through the package."""
        tests.tm.ok(callable(FlextContainer))
        tests.tm.that(c, none=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("name", "value", "unit"),
        [
            ("requests", 1.0, c.Aggregation.COUNT),
            ("latency", 12.5, "ms"),
            ("throughput", 3.0, "rps"),
        ],
    )
    def test_flext_metric_returns_metric_with_provided_state(
        name: str,
        value: float,
        unit: str,
    ) -> None:
        """flext_metric succeeds and exposes the supplied fields on the entity."""
        result = flext_metric(name, value, unit)

        tests.tm.ok(result.success)
        metric = result.value
        tests.tm.that(metric.name, eq=name)
        tests.tm.that(metric.value, eq=value)
        tests.tm.that(metric.unit, eq=unit)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("name", "value"), [("", 1.0), ("valid", float("nan"))]
    )
    def test_flext_metric_fails_on_invalid_input(name: str, value: float) -> None:
        """flext_metric reports failure with an error for invalid inputs."""
        result = flext_metric(name, value)

        tests.tm.fail(result.success)
        tests.tm.ok(bool(result.error))

    @staticmethod
    def test_flext_trace_generates_trace_id_when_absent() -> None:
        """flext_trace succeeds and synthesizes a non-empty trace id."""
        result = flext_trace("checkout")

        tests.tm.ok(result.success)
        trace = result.value
        tests.tm.that(trace.name, eq="checkout")
        tests.tm.ok(bool(trace.trace_id))

    @staticmethod
    def test_flext_trace_preserves_explicit_trace_id() -> None:
        """A caller-supplied trace id is retained on the entity."""
        result = flext_trace("checkout", trace_id="trace-123")

        tests.tm.ok(result.success)
        tests.tm.that(result.value.trace_id, eq="trace-123")

    @staticmethod
    def test_flext_trace_fails_on_empty_name() -> None:
        """flext_trace rejects an empty name with a failure result."""
        result = flext_trace("")

        tests.tm.fail(result.success)
        tests.tm.ok(bool(result.error))

    @staticmethod
    def test_flext_alert_applies_defaults_and_provided_fields() -> None:
        """flext_alert builds an alert with supplied title/message and defaults."""
        result = flext_alert(title="Disk full", message="Root volume at 95%")

        tests.tm.ok(result.success)
        alert = result.value
        tests.tm.that(alert.title, eq="Disk full")
        tests.tm.that(alert.message, eq="Root volume at 95%")
        tests.tm.ok(bool(alert.severity))

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "status",
        [
            c.Observability.HealthStatus.HEALTHY,
            c.Observability.HealthStatus.DEGRADED,
            c.Observability.HealthStatus.UNHEALTHY,
        ],
    )
    def test_flext_health_check_records_component_and_status(
        status: c.Observability.HealthStatus,
    ) -> None:
        """flext_health_check echoes the component and status on the entity."""
        result = flext_health_check("flext-observability", status)

        tests.tm.ok(result.success)
        health = result.value
        tests.tm.that(health.component, eq="flext-observability")
        tests.tm.that(health.status, eq=status.value)

    @staticmethod
    def test_flext_health_check_fails_on_empty_component() -> None:
        """flext_health_check rejects an empty component name."""
        result = flext_health_check("")

        tests.tm.fail(result.success)
        tests.tm.ok(bool(result.error))

    @staticmethod
    def test_active_registry_is_a_stable_singleton() -> None:
        """active_registry returns the same cached instance across calls."""
        first = FlextObservability.active_registry()
        second = FlextObservability.active_registry()

        tests.tm.ok(first is second)
