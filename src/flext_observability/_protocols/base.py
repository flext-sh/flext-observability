"""Base protocol facade for flext-observability.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from flext_cli import FlextCliProtocols


class FlextObservabilityProtocolsBase:
    """FLEXT Observability transport protocol namespace."""

    @runtime_checkable
    class ObservabilityConfigNamespace(FlextCliProtocols.BaseModel, Protocol):
        """Structural data contract projected from the owning model."""


__all__: list[str] = ["FlextObservabilityProtocolsBase"]
