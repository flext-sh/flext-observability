"""Service base for flext-observability tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import override

from flext_tests import FlextTestsServiceBase

import tests
from tests import p


class TestsFlextObservabilityServiceBase(FlextTestsServiceBase):
    """Observability test service base with source and test settings namespaces."""

    # NOTE (multi-agent): flext-tests owns fetch_settings; this project
    # declares only its more-specific bootstrap settings type.
    @classmethod
    @override
    def runtime_bootstrap_options(cls) -> p.RuntimeBootstrapOptions:
        return tests.m.RuntimeBootstrapOptions(
            settings_type=tests.TestsFlextObservabilitySettings
        )

    class TestsFlextObservability:
        """Canonical namespace for test service base."""


s = TestsFlextObservabilityServiceBase

__all__: list[str] = ["TestsFlextObservabilityServiceBase", "s"]
