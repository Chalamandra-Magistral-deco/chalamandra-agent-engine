"""Shared retry delay helper for HTTP-based model adapters."""

from __future__ import annotations

from typing import Any


def compute_retry_delay(response: Any, attempt: int) -> float:
    """Compute seconds to wait before retrying a rate-limited request.

    Uses the ``Retry-After`` response header (seconds) when present and
    numeric; otherwise falls back to exponential backoff ``2**attempt``.

    Args:
        response: HTTP response object exposing ``headers.get("Retry-After")``.
        attempt: Zero-based retry attempt index.

    Returns:
        Delay in seconds (non-negative float).
    """
    retry_after = response.headers.get("Retry-After")
    if retry_after:
        try:
            return float(retry_after)
        except ValueError:
            pass
    return float(2 ** attempt)
