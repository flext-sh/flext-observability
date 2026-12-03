# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Observability. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_observability._protocols.base import FlextObservabilityProtocolsBase
    from flext_observability._protocols.domains import (
        FlextObservabilityProtocolsDomains,
    )


__all__: tuple[str, ...] = (
    "FlextObservabilityProtocolsBase",
    "FlextObservabilityProtocolsDomains",
)

install_lazy_exports(
    __name__,
    globals(),
    {
        "FlextObservabilityProtocolsBase": ".base",
        "FlextObservabilityProtocolsDomains": ".domains",
    },
    public_exports=__all__,
    deferred_members=(
        "FlextObservabilityProtocolsBase",
        "FlextObservabilityProtocolsDomains",
    ),
)
