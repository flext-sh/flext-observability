# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Observability. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_observability._utilities.base import FlextObservabilityUtilitiesBase
    from flext_observability._utilities.domains import (
        FlextObservabilityUtilitiesDomains,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextObservabilityUtilitiesBase": ".base",
    "FlextObservabilityUtilitiesDomains": ".domains",
}
__all__ = ("FlextObservabilityUtilitiesBase", "FlextObservabilityUtilitiesDomains")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
