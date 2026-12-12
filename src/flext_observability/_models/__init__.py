# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Observability. Models package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_observability._models.base import FlextObservabilityModelsBase
    from flext_observability._models.domains import FlextObservabilityModelsDomains


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextObservabilityModelsBase": ".base",
    "FlextObservabilityModelsDomains": ".domains",
}
__all__ = ("FlextObservabilityModelsBase", "FlextObservabilityModelsDomains")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
