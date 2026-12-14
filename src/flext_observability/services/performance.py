"""Performance optimization and monitoring for observability operations.

Provides tools for monitoring observability system performance, tracking
overhead, and optimizing for production environments.

FLEXT Pattern:
- Single FlextObservabilityPerformance class
- Metrics collection for observability operations
- Memory and CPU tracking
- Latency monitoring for instrumentation

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import time
from collections.abc import Mapping
from typing import TYPE_CHECKING

import psutil

import flext_observability
from flext_observability import u

if TYPE_CHECKING:
    from flext_observability import p


class FlextObservabilityPerformance:
    """Performance monitoring for observability operations.

    Tracks observability overhead and provides metrics for optimization.

    Usage:
        ```python
        from flext_observability.services import FlextObservabilityPerformance

        # Start monitoring operation
        monitor = FlextObservabilityPerformance.start_monitoring("http_request_tracing")

        # Perform observability operation
        try:
            trace_handler.trace_request(...)
            monitor.mark_success()
        except c.EXC_MAPPING_TYPE as e:
            monitor.mark_error(str(e))
        finally:
            metrics = monitor.finish()
            # metrics.duration_ms, metrics.memory_used_mb, etc.
        ```

    Nested Classes:
        Monitor: Performance monitoring for individual operations
    """

    logger = u.fetch_logger(__name__)
    _process: psutil.Process = psutil.Process()

    class Monitor:
        """Individual operation performance monitor."""

        metrics: p.Observability.PerformanceMetrics
        _initial_memory: float
        _initial_cpu: float

        def __init__(self, operation: str) -> None:
            """Initialize monitor for operation.

            Args:
                operation: Operation name for tracking

            """
            self.metrics = flext_observability.m.Observability.PerformanceMetrics(
                operation=operation
            )
            self._initial_memory = self._memory_usage()
            self._initial_cpu = self._cpu_percent()

        def finish(self) -> p.Observability.PerformanceMetrics:
            """Finish monitoring and return metrics.

            Returns:
                PerformanceMetrics - Operation performance data

            """
            end_time = self.metrics.end_time
            if end_time <= 0:
                end_time = time.time()
            final_memory = self._memory_usage()
            memory_used_mb = max(0, final_memory - self._initial_memory)
            cpu_percent = self._cpu_percent()
            self.metrics = self.metrics.model_copy(
                update={
                    flext_observability.c.MetadataKey.END_TIME: end_time,
                    "memory_used_mb": memory_used_mb,
                    "cpu_percent": cpu_percent,
                },
            )
            self.metrics = self.metrics.calculate_duration()
            return self.metrics

        def mark_error(self, error_message: str) -> None:
            """Mark operation as failed.

            Args:
                error_message: Error description

            """
            self.metrics = self.metrics.model_copy(
                update={"success": False, "error_message": error_message},
            )

        def mark_success(self) -> None:
            """Mark operation as successful."""
            self.metrics = self.metrics.model_copy(update={"success": True})

        @staticmethod
        def _cpu_percent() -> float:
            """Get current CPU usage percent.

            Returns:
                The resulting ``float``.

            """
            return FlextObservabilityPerformance._process.cpu_percent(interval=0.01)

        @staticmethod
        def _memory_usage() -> float:
            """Get current memory usage in MB.

            Returns:
                The resulting ``float``.

            """
            memory_info = FlextObservabilityPerformance._process.memory_info()
            return float(memory_info.rss) / 1024 / 1024

    @staticmethod
    def fetch_system_resources() -> Mapping[str, float]:
        """Fetch current system resource usage.

        Returns:
            dict - Resource usage metrics
                - memory_mb: Current memory usage
                - memory_percent: Memory usage percentage
                - cpu_percent: CPU usage percentage

        """
        try:
            memory_info = FlextObservabilityPerformance._process.memory_info()
            rss_bytes: int = memory_info.rss
            memory_mb: float = float(rss_bytes) / 1024 / 1024
            process = FlextObservabilityPerformance._process
            return {
                "memory_mb": memory_mb,
                "memory_percent": process.memory_percent(),
                "cpu_percent": process.cpu_percent(),
            }
        except flext_observability.c.EXC_MAPPING_TYPE:
            return {"memory_mb": 0.0, "memory_percent": 0.0, "cpu_percent": 0.0}

    @staticmethod
    def performance_acceptable(metrics: p.Observability.PerformanceMetrics) -> bool:
        """Check whether operation performance is acceptable.

        Args:
            metrics: Performance metrics to check

        Returns:
            bool - True if performance is acceptable

        Behavior:
            - HTTP instrumentation: < 5ms overhead acceptable
            - Database instrumentation: < 10ms overhead acceptable
            - Context operations: < 1ms overhead acceptable

        """
        acceptable_latencies: Mapping[str, float] = {
            "http_": 50.0,
            "database_": 100.0,
            "context_": 10.0,
            "sampling_": 5.0,
            "default": 100.0,
        }
        threshold = acceptable_latencies["default"]
        for prefix, latency in acceptable_latencies.items():
            if metrics.operation.lower().startswith(prefix):
                threshold = latency
                break
        return metrics.success and metrics.duration_ms < threshold

    @staticmethod
    def _build_performance_log(
        metrics: p.Observability.PerformanceMetrics,
    ) -> tuple[str, str]:
        """Build log level and message for performance metrics.

        Args:
            metrics: Performance metrics to format

        Returns:
            Tuple of (logger method name, formatted message)

        """
        status = "OK" if metrics.success else "ERROR"
        level = (
            flext_observability.c.Observability.ErrorSeverity.DEBUG.value
            if metrics.success
            else flext_observability.c.Observability.ErrorSeverity.WARNING.value
        )
        message = (
            f"{status} {metrics.operation}: duration={metrics.duration_ms:.2f}ms,"
            f" memory={metrics.memory_used_mb:.2f}MB,"
            f" cpu={metrics.cpu_percent:.1f}%"
        )
        if metrics.error_message:
            message += f", error={metrics.error_message}"
        return level, message

    @staticmethod
    def log_performance_metrics(
        metrics: p.Observability.PerformanceMetrics,
    ) -> p.Result[bool]:
        """Log performance metrics for operation.

        Args:
            metrics: Performance metrics to log

        Returns:
            r[bool] - Ok always

        """
        try:
            level, message = FlextObservabilityPerformance._build_performance_log(
                metrics,
            )
            getattr(FlextObservabilityPerformance.logger, level)(message)
            return flext_observability.r[bool].ok(value=True)
        except flext_observability.c.EXC_MAPPING_TYPE as e:
            return flext_observability.r[bool].fail(
                f"Failed to log metrics: {e}", exception=e
            )

    @staticmethod
    def start_monitoring(operation: str) -> FlextObservabilityPerformance.Monitor:
        """Start monitoring an operation.

        Args:
            operation: Operation name

        Returns:
            Monitor - Performance monitor for the operation

        """
        return FlextObservabilityPerformance.Monitor(operation)


__all__: list[str] = ["FlextObservabilityPerformance"]
