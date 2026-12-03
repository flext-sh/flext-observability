# AUTO-GENERATED FILE — Regenerate with: make check
"""FLEXT Observability Utilities - Centralized domain utilities.

Unified utilities facade inheriting core FLEXT utilities.
Provides namespace classes for performance and sampling operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from flext_cli import FlextCliUtilities

from flext_observability._utilities import FlextObservabilityUtilitiesDomains


class FlextObservabilityUtilities(FlextCliUtilities):
    """Centralized utilities for FLEXT Observability.

    Inherits CLI FLEXT utilities, providing additional namespace classes
    for observability domain operations.
    """

    class Observability(
        FlextObservabilityUtilitiesDomains,
    ):
        """Observability-specific project utilities."""


u = FlextObservabilityUtilities
__all__: list[str] = ["FlextObservabilityUtilities", "u"]
