"""Tests for the HTTP checker, using a fake transport (no real network)."""
import asyncio

import httpx

from worker.checker import check_url


def run_check(handler) -> object:
    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            return await check_url(client, "https://example.com")
    return asyncio.run(go())


def test_200_is_up():
    result = run_check(lambda request: httpx.Response(200))
    assert result.ok and result.status_code == 200 and result.error is None
    assert result.latency_ms is not None


def test_500_is_down():
    result = run_check(lambda request: httpx.Response(500))
    assert not result.ok and result.error == "HTTP 500"


def test_404_is_down():
    assert not run_check(lambda request: httpx.Response(404)).ok


def test_connection_error_is_down():
    def fail(request):
        raise httpx.ConnectError("refused")
    result = run_check(fail)
    assert not result.ok and result.status_code is None and result.error == "ConnectError"


def test_timeout_is_down():
    def slow(request):
        raise httpx.ReadTimeout("too slow")
    result = run_check(slow)
    assert not result.ok and result.error.startswith("Timeout")
