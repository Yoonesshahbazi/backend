"""Adaptive polite delays between store HTTP calls."""
from __future__ import annotations

import threading
import time


class AdaptiveThrottle:
    """Shrink delay after OK streaks; grow on 429/5xx."""

    def __init__(
        self,
        *,
        start_ms: float = 220.0,
        min_ms: float = 80.0,
        max_ms: float = 2000.0,
    ):
        self.delay_ms = start_ms
        self.min_ms = min_ms
        self.max_ms = max_ms
        self._ok_streak = 0
        self._lock = threading.Lock()

    def after_ok(self) -> None:
        with self._lock:
            self._ok_streak += 1
            if self._ok_streak >= 3:
                self.delay_ms = max(self.min_ms, self.delay_ms * 0.88)
                self._ok_streak = 0

    def after_error(self, status: int | None = None) -> None:
        with self._lock:
            self._ok_streak = 0
            bump = 1.85 if status in (429, 503, 502) else 1.35
            self.delay_ms = min(self.max_ms, self.delay_ms * bump)

    def pause(self, multiplier: float = 1.0) -> None:
        with self._lock:
            ms = self.delay_ms * multiplier
        time.sleep(max(0.0, ms) / 1000.0)

    def reset(self) -> None:
        with self._lock:
            self.delay_ms = 220.0
            self._ok_streak = 0


# Process-wide throttle shared by scrapers (per-origin burst control is later).
throttle = AdaptiveThrottle()


def polite_pause(multiplier: float = 1.0) -> None:
    throttle.pause(multiplier)
