# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Observability. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_observability._typings.base import FlextObservabilityTypingsBase
    from flext_observability._typings.domains import FlextObservabilityTypingsDomains


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextObservabilityTypingsBase": ".base",
    "FlextObservabilityTypingsDomains": ".domains",
}
__all__ = ("FlextObservabilityTypingsBase", "FlextObservabilityTypingsDomains")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
