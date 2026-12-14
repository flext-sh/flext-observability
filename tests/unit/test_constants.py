"""Behavioral tests for flext_observability.constants public contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import flext_infra

import tests
from tests import c

_Obs = c.Observability


class TestsFlextObservabilityConstantsUnit:
    """Public-contract behavior of the observability constants facade."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("member", "expected"),
        [
            (_Obs.MetricType.COUNTER, c.MetricType.COUNTER),
            (_Obs.MetricType.GAUGE, c.MetricType.GAUGE),
            (_Obs.MetricType.HISTOGRAM, c.MetricType.HISTOGRAM),
            (_Obs.MetricType.SUMMARY, c.MetricType.SUMMARY),
            (_Obs.AlertLevel.INFO, "info"),
            (_Obs.AlertLevel.WARNING, "warning"),
            (_Obs.AlertLevel.ERROR, "error"),
            (_Obs.AlertLevel.CRITICAL, "critical"),
            (_Obs.TraceStatus.STARTED, "started"),
            (_Obs.TraceStatus.RUNNING, "running"),
            (_Obs.TraceStatus.COMPLETED, "completed"),
            (_Obs.TraceStatus.FAILED, "failed"),
            (_Obs.HealthStatus.HEALTHY, "healthy"),
            (_Obs.HealthStatus.DEGRADED, "degraded"),
            (_Obs.HealthStatus.UNHEALTHY, "unhealthy"),
            (_Obs.ErrorSeverity.DEBUG, "debug"),
            (_Obs.ErrorSeverity.CRITICAL, "critical"),
        ],
        ids=repr,
    )
    def test_strenum_members_carry_stable_string_values(
        member: str,
        expected: str,
    ) -> None:
        """Each StrEnum member is usable as its documented string value."""
        tests.tm.that(member, eq=expected)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("alias", "source"),
        [
            (_Obs.ALERT_LEVEL_INFO, _Obs.AlertLevel.INFO),
            (_Obs.ALERT_LEVEL_WARNING, _Obs.AlertLevel.WARNING),
            (_Obs.ALERT_LEVEL_ERROR, _Obs.AlertLevel.ERROR),
            (_Obs.ALERT_LEVEL_CRITICAL, _Obs.AlertLevel.CRITICAL),
            (_Obs.TRACE_STATUS_STARTED, _Obs.TraceStatus.STARTED),
            (_Obs.TRACE_STATUS_RUNNING, _Obs.TraceStatus.RUNNING),
            (_Obs.TRACE_STATUS_COMPLETED, _Obs.TraceStatus.COMPLETED),
            (_Obs.TRACE_STATUS_FAILED, _Obs.TraceStatus.FAILED),
            (_Obs.HEALTH_STATUS_HEALTHY, _Obs.HealthStatus.HEALTHY),
            (_Obs.HEALTH_STATUS_DEGRADED, _Obs.HealthStatus.DEGRADED),
            (_Obs.HEALTH_STATUS_UNHEALTHY, _Obs.HealthStatus.UNHEALTHY),
            (_Obs.LOG_LEVEL_DEBUG, _Obs.ErrorSeverity.DEBUG),
            (_Obs.LOG_LEVEL_INFO, _Obs.ErrorSeverity.INFO),
            (_Obs.LOG_LEVEL_WARNING, _Obs.ErrorSeverity.WARNING),
            (_Obs.LOG_LEVEL_ERROR, _Obs.ErrorSeverity.ERROR),
            (_Obs.LOG_LEVEL_CRITICAL, _Obs.ErrorSeverity.CRITICAL),
        ],
        ids=repr,
    )
    def test_flat_alias_stays_consistent_with_its_enum_source(
        alias: str,
        source: str,
    ) -> None:
        """Flat string aliases must equal the value of the enum they derive from."""
        tests.tm.that(alias, eq=source)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "unit",
        [
            _Obs.METRIC_UNIT_COUNT,
            _Obs.METRIC_UNIT_PERCENT,
            _Obs.METRIC_UNIT_BYTES,
            _Obs.METRIC_UNIT_SECONDS,
        ],
    )
    def test_metric_unit_alias_is_a_recognized_valid_unit(unit: str) -> None:
        """Every exposed metric-unit alias belongs to the valid-units set."""
        tests.tm.that(_Obs.METRIC_VALID_UNITS, has=unit)

    @staticmethod
    def test_strenum_values_are_unique_per_enum() -> None:
        """The @unique contract holds: no duplicate values within an enum."""
        for enum_cls in (
            _Obs.MetricType,
            _Obs.AlertLevel,
            _Obs.TraceStatus,
            _Obs.HealthStatus,
            _Obs.ErrorSeverity,
        ):
            values = [member.value for member in enum_cls]
            tests.tm.that(len(set(values)), eq=len(values))

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "length",
        [
            _Obs.MAX_METRIC_NAME_LENGTH,
            _Obs.MAX_TRACE_NAME_LENGTH,
            _Obs.MAX_ALERT_MESSAGE_LENGTH,
            _Obs.MAX_LOG_MESSAGE_LENGTH,
        ],
    )
    def test_validation_length_limits_are_positive(length: int) -> None:
        """All maximum-length limits are strictly positive bounds."""
        tests.tm.that(length, gt=0)

    @staticmethod
    def test_message_limits_are_wider_than_name_limits() -> None:
        """Free-text message limits must exceed the stricter name limits."""
        tests.tm.that(_Obs.MAX_ALERT_MESSAGE_LENGTH, gt=_Obs.MAX_METRIC_NAME_LENGTH)
        tests.tm.that(_Obs.MAX_LOG_MESSAGE_LENGTH, gt=_Obs.MAX_TRACE_NAME_LENGTH)

    @staticmethod
    def test_service_defaults_expose_documented_values() -> None:
        """Default service identity constants match their published contract."""
        tests.tm.that(_Obs.DEFAULT_SERVICE_NAME, eq="flext-service")
        tests.tm.that(_Obs.DEFAULT_ENVIRONMENT, eq="development")
        tests.tm.that(_Obs.DEFAULT_SETTINGS_SERVICE_NAME, eq="flext-observability")
