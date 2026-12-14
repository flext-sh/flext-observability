"""Generic FLEXT Observability Services.

Minimal, generic services following SOLID principles with complete delegation
to FLEXT core.
Single unified class for all observability operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core import FlextContainer

import flext_observability
from flext_observability import p, t

if TYPE_CHECKING:
    from typing import ClassVar


class FlextObservabilityServices:
    """Generic observability services delegating to FLEXT core patterns.

    Single unified class providing generic observability operations through
    complete delegation to FlextContainer, `u.fetch_logger(...)` / `p.Logger`,
    and r patterns.
    No domain-specific logic - pure generic foundation.
    """

    _container_type: ClassVar[p.ContainerType] = FlextContainer

    def __init__(self) -> None:
        """Initialize with FLEXT core components."""
        super().__init__()
        self._container = self._container_type.shared()
        self.logger = flext_observability.u.fetch_logger(__name__)

    @property
    def container(self) -> p.Container:
        """Access FLEXT container."""
        return self._container

    @property
    def health_service(self) -> p.Dict | None:
        """Generic health service - not implemented in base service."""
        return None

    def create_alert(self, **kwargs: t.Scalar) -> p.Result[p.Dict]:
        """Create a generic alert - not implemented in base service.

        Returns:
            The resulting ``p.Result[p.Dict]``.

        """
        requested_keys: t.JsonValueList = list(kwargs)
        self.logger.debug(
            "create_alert not implemented in generic service",
            requested_keys=requested_keys,
        )
        return flext_observability.r[p.Dict].fail(
            "Alert creation not implemented in generic service"
        )

    @staticmethod
    def metrics_summary() -> p.Result[p.Dict]:
        """Summarize generic metrics - not implemented in base service.

        Returns:
            The resulting ``p.Result[p.Dict]``.

        """
        return flext_observability.r[p.Dict].fail(
            "Metrics summary not implemented in generic service"
        )

    @staticmethod
    def status() -> p.Result[p.Dict]:
        """Resolve generic service status through FLEXT patterns.

        Returns:
            The resulting ``p.Result[p.Dict]``.

        """
        try:
            status = {
                "service": "flext_observability",
                "status": "operational",
                "timestamp": "now",
                "version": "generic",
            }
            status_result = flext_observability.m.Dict({
                "service": status["service"],
                "status": status["status"],
                "timestamp": status["timestamp"],
                "version": status["version"],
            })
            return flext_observability.r[p.Dict].ok(status_result)
        except flext_observability.c.EXC_MAPPING_TYPE as e:
            return flext_observability.r[p.Dict].fail_op("Status check", e)

    @staticmethod
    def process_entry(entry_data: p.Dict) -> p.Result[p.Dict]:
        """Process generic observability entry through FLEXT patterns.

        Returns:
            The resulting ``p.Result[p.Dict]``.

        """
        try:
            if not entry_data:
                return flext_observability.r[p.Dict].fail("Entry data required")
            processed = entry_data.model_copy(deep=True)
            processed["processed_at"] = "now"
            processed["processor"] = "flext_observability"
            return flext_observability.r[p.Dict].ok(processed)
        except flext_observability.c.EXC_MAPPING_TYPE as e:
            return flext_observability.r[p.Dict].fail_op("Entry processing", e)


__all__: list[str] = ["FlextObservabilityServices"]
