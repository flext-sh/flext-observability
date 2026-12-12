# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Observability. Constants package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_observability._constants.base import FlextObservabilityConstantsBase
    from flext_observability._constants.domains import (
        FlextObservabilityConstantsDomains,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextObservabilityConstantsBase": ".base",
    "FlextObservabilityConstantsDomains": ".domains",
}
__all__ = ("FlextObservabilityConstantsBase", "FlextObservabilityConstantsDomains")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
