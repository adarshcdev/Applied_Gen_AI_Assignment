"""DoS protection: per-user token bucket, max query length, max concurrent requests."""
from __future__ import annotations

import threading
import time
from contextlib import contextmanager


class DoSGuard:
    def __init__(self, rate_per_min: float = 30, burst: int = 10, max_chars: int = 2000, max_concurrent: int = 4):
        self.rate = rate_per_min / 60.0
        self.burst = burst
        self.max_chars = max_chars
        self._buckets: dict[str, tuple[float, float]] = {}  # user -> (tokens, last_ts)
        self._lock = threading.Lock()
        self._sem = threading.BoundedSemaphore(max_concurrent)

    def check(self, user: str, query: str):
        """(ok, reason, detail). Consumes one token on success."""
        if len(query) > self.max_chars:
            return False, "query_too_long", {"chars": len(query), "max": self.max_chars}
        if not query.strip():
            return False, "empty_query", {}
        now = time.monotonic()
        with self._lock:
            tokens, last = self._buckets.get(user, (float(self.burst), now))
            tokens = min(self.burst, tokens + (now - last) * self.rate)
            if tokens < 1:
                self._buckets[user] = (tokens, now)
                return False, "rate_limited", {"retry_after_s": round((1 - tokens) / self.rate, 2)}
            self._buckets[user] = (tokens - 1, now)
        return True, "", {}

    @contextmanager
    def slot(self):
        """Yields False when all concurrency slots are busy (caller refuses instead of queueing)."""
        got = self._sem.acquire(blocking=False)
        try:
            yield got
        finally:
            if got:
                self._sem.release()
