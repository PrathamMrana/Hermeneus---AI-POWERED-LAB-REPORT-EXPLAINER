"""Lightweight in-memory sliding-window rate limiter for auth and upload endpoints."""

from collections import defaultdict, deque
import threading
import time
from fastapi import HTTPException, Request, status

from app.core.config import RATE_LIMIT_ENABLED, TRUST_PROXY_HEADERS

_LOCK = threading.Lock()
_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


def get_client_key(request: Request, suffix: str = "") -> str:
    host = request.client.host if request.client else "unknown"
    if TRUST_PROXY_HEADERS:
        forwarded = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
        real_ip = request.headers.get("x-real-ip", "").strip()
        host = forwarded or real_ip or host
    return f"{host}:{suffix}" if suffix else host


def enforce_rate_limit(
    bucket_name: str,
    subject_key: str,
    max_requests: int,
    window_seconds: int = 60,
) -> None:
    """Raise HTTP 429 when `subject_key` exceeds `max_requests` within `window_seconds`."""
    if not RATE_LIMIT_ENABLED or max_requests <= 0:
        return

    now = time.monotonic()
    cutoff = now - window_seconds
    composite_key = f"{bucket_name}:{subject_key}"

    with _LOCK:
        entries = _BUCKETS[composite_key]
        while entries and entries[0] < cutoff:
            entries.popleft()
        if len(entries) >= max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please wait a moment before trying again.",
            )
        entries.append(now)


def reset_rate_limiter() -> None:
    """Clear rate limiter buckets (used in isolated tests)."""
    with _LOCK:
        _BUCKETS.clear()
