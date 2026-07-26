"""Throttle SyncJob progress / log DB writes during long crawls."""
from __future__ import annotations

import time
from typing import Callable


class ProgressThrottler:
    """Forward progress payloads at most every N seconds or Δ% change."""

    def __init__(
        self,
        callback: Callable[[dict], None] | None,
        *,
        min_seconds: float = 12.0,
        min_pct_delta: float = 4.0,
    ):
        self.callback = callback
        self.min_seconds = min_seconds
        self.min_pct_delta = min_pct_delta
        self._last_t = 0.0
        self._last_pct = -999.0

    def __call__(self, payload: dict) -> None:
        if not self.callback:
            return
        status = payload.get('status') or ''
        phase = payload.get('phase') or ''
        force = status in ('completed', 'failed') or phase in ('completed', 'failed')
        now = time.monotonic()
        pct = float(payload.get('progress_pct') or 0)
        if (
            force
            or (now - self._last_t) >= self.min_seconds
            or abs(pct - self._last_pct) >= self.min_pct_delta
        ):
            self._last_t = now
            self._last_pct = pct
            self.callback(payload)


class LogBatcher:
    """Append log lines; flush to callback periodically."""

    def __init__(
        self,
        flush: Callable[[str], None] | None,
        *,
        min_seconds: float = 12.0,
        max_lines: int = 24,
    ):
        self.flush = flush
        self.min_seconds = min_seconds
        self.max_lines = max_lines
        self._buf: list[str] = []
        self._last_t = 0.0

    def __call__(self, msg: str) -> None:
        line = str(msg)
        if not self.flush:
            return
        self._buf.append(line)
        now = time.monotonic()
        if len(self._buf) >= self.max_lines or (now - self._last_t) >= self.min_seconds:
            self._emit()

    def _emit(self) -> None:
        if not self._buf or not self.flush:
            return
        text = '\n'.join(self._buf)
        self._buf.clear()
        self._last_t = time.monotonic()
        self.flush(text)

    def close(self) -> None:
        self._emit()
