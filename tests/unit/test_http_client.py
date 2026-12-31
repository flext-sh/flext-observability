"""Instrumentation of clients that expose only the public client surface.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import asyncio

from flext_observability import FlextObservability
from tests import t, tm


class TestsObservabilityHttpClient:
    """The traced request keeps the calling convention of the client."""

    class Response:
        """Response of the in-memory clients."""

        status_code = 200

        def __init__(self, sent_headers: t.JsonValue) -> None:
            """Keep the headers that reached the client."""
            self.sent_headers = sent_headers

    class SyncClient:
        """Client whose request answers directly."""

        @staticmethod
        def request(
            _method: str, _url: str, **options: t.JsonValue
        ) -> TestsObservabilityHttpClient.Response:
            """Answer at once.

            Returns:
                The response carrying the received headers.

            """
            return TestsObservabilityHttpClient.Response(options.get("headers"))

    class AsyncClient:
        """Client whose request is awaited and that closes with ``aclose``."""

        @staticmethod
        async def request(
            _method: str, _url: str, **options: t.JsonValue
        ) -> TestsObservabilityHttpClient.Response:
            """Answer when awaited.

            Returns:
                The response carrying the received headers.

            """
            await asyncio.sleep(0)
            return TestsObservabilityHttpClient.Response(options.get("headers"))

        @staticmethod
        async def aclose() -> None:
            """Close the client."""
            await asyncio.sleep(0)

    @staticmethod
    def teardown_method() -> None:
        """Leave no correlation id to the next test."""
        FlextObservability.clear_correlation_id()

    def test_sync_client_answers_directly(self) -> None:
        """An instrumented sync client returns the response and sends the context."""
        client = self.SyncClient()
        tm.ok(FlextObservability.HTTPX.setup_instrumentation(client))
        FlextObservability.update_correlation_id("sync-operation")
        response = client.request("GET", "https://service.invalid/users")
        tm.that(response.status_code, eq=200)
        tm.that(str(response.sent_headers), has="sync-operation")

    def test_async_client_is_still_awaited(self) -> None:
        """An instrumented async client is awaited and sends the context."""
        client = self.AsyncClient()
        tm.ok(FlextObservability.HTTPX.setup_instrumentation(client))
        FlextObservability.update_correlation_id("async-operation")
        response = asyncio.run(client.request("GET", "https://service.invalid/users"))
        tm.that(response.status_code, eq=200)
        tm.that(str(response.sent_headers), has="async-operation")

    def test_each_new_client_is_instrumented(self) -> None:
        """A client that takes the address of a freed one is instrumented too."""
        for _ in range(20):
            client = self.SyncClient()
            tm.ok(FlextObservability.HTTPX.setup_instrumentation(client))
            tm.that("request" in vars(client), eq=True)
            # The static double forms no reference cycle: this frees it at once.
            del client
