"""Performs one HTTP check. Knows nothing about the database."""
import time
from dataclasses import dataclass

import httpx

TIMEOUT_SECONDS = 10


@dataclass
class CheckResult:
    ok: bool
    status_code: int | None
    latency_ms: int | None
    error: str | None


async def check_url(client: httpx.AsyncClient, url: str) -> CheckResult:
    start = time.perf_counter()
    try:
        response = await client.get(url, timeout=TIMEOUT_SECONDS, follow_redirects=True)
    except httpx.TimeoutException:
        return CheckResult(ok=False, status_code=None, latency_ms=None, error=f"Timeout after {TIMEOUT_SECONDS} s")
    except httpx.HTTPError as exc:
        # DNS failure, connection refused, TLS error...
        return CheckResult(ok=False, status_code=None, latency_ms=None, error=type(exc).__name__)

    latency_ms = int((time.perf_counter() - start) * 1000)
    ok = response.status_code < 400  # 2xx and 3xx = up; 4xx and 5xx = down
    error = None if ok else f"HTTP {response.status_code}"
    return CheckResult(ok=ok, status_code=response.status_code, latency_ms=latency_ms, error=error)
