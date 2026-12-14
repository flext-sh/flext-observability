"""Shared service foundation for flext-observability components.

Provides typed access to the registered ``observability`` settings namespace while
preserving flext-core service runtime behavior.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from abc import ABC
from collections.abc import MutableSequence
from typing import TYPE_CHECKING

from flext_core import FlextService

import flext_observability

if TYPE_CHECKING:
    from flext_observability import p


class FlextObservabilityServiceBase[TDomainResult](FlextService[TDomainResult], ABC):
    """Base class for flext-observability services with typed API settings access."""

    @classmethod
    def runtime_bootstrap_options(cls) -> p.RuntimeBootstrapOptions:
        """Return runtime bootstrap options for observability services."""
        return flext_observability.m.RuntimeBootstrapOptions(
            settings_type=flext_observability.FlextObservabilitySettings
        )


s = FlextObservabilityServiceBase

__all__: MutableSequence[str] = ["FlextObservabilityServiceBase", "s"]
