"""Safety limits shared by trace walks: depth (RECALL_MAX_DEPTH) and time (R-07)."""
from __future__ import annotations

import time
from typing import Callable, Optional

from .. import config
from ..errors import TraceLimitError, TraceTimeoutError


class Guard:
    def __init__(self, max_depth: Optional[int], timeout_seconds: Optional[float],
                 monotonic: Callable[[], float] = time.monotonic) -> None:
        self.max_depth = config.settings.recall_max_depth if max_depth is None else max_depth
        timeout = config.settings.trace_timeout_seconds if timeout_seconds is None else timeout_seconds
        self._mono = monotonic
        self._deadline = monotonic() + timeout
        self._ticks = 0
        self.timeout = timeout

    def tick(self) -> None:
        if self._ticks % 256 == 0 and self._mono() >= self._deadline:
            raise TraceTimeoutError(f"trace exceeded {self.timeout} seconds")
        self._ticks += 1

    def check_depth(self, level: int) -> None:
        if level > self.max_depth:
            raise TraceLimitError(
                f"trace is deeper than RECALL_MAX_DEPTH={self.max_depth}; "
                "refusing to return a pruned result")
