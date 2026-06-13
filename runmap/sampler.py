from __future__ import annotations

import sys
import traceback
from collections import defaultdict
from time import perf_counter
from typing import Any

from runmap.models import TraceRecord


def _check_unix() -> None:
    if sys.platform == "win32":
        raise RuntimeError(
            "--sample is not available on Windows. "
            "signal.setitimer is a Unix-only API. "
            "Use the default tracer mode instead."
        )


class Sampler:
    """Signal-based 100 Hz stack sampler, Unix only"""

    def __init__(self, interval: float = 0.01) -> None:
        _check_unix()
        import signal  # noqa: PLC0415 - intentional lazy import; fails on Windows
        self._signal = signal
        self._interval = interval
        self._counts: dict[tuple[str, ...], int] = defaultdict(int)
        self._start_time: float = 0.0
        self._end_time: float = 0.0
        self._prev_handler: Any = signal.SIG_DFL

    def _handle(self, signum: int, frame: Any) -> None:  # noqa: ARG002
        stack = traceback.extract_stack(frame)
        # Build a tuple of qualnames from bottom (oldest) to top (newest)
        names = tuple(
            f"{s.name}" for s in stack
            if s.filename and "<" not in s.filename  # skip builtins / frozen
        )
        if names:
            self._counts[names] += 1

    def start(self) -> None:
        self._start_time = perf_counter()
        self._prev_handler = self._signal.signal(self._signal.SIGALRM, self._handle)
        self._signal.setitimer(self._signal.ITIMER_REAL, self._interval, self._interval)

    def stop(self) -> None:
        self._signal.setitimer(self._signal.ITIMER_REAL, 0)
        self._signal.signal(self._signal.SIGALRM, self._prev_handler)
        self._end_time = perf_counter()

    def to_records(self) -> list[TraceRecord]:
        """Convert sample counts to a flat list of TraceRecord approximations"""
        total_samples = sum(self._counts.values())
        if total_samples == 0:
            return []

        elapsed = self._end_time - self._start_time
        # Each sample represents ~interval seconds of wall time
        seconds_per_sample = elapsed / total_samples

        # Aggregate: for each unique (parent, child) pair count inclusive samples
        inclusive: dict[str, int] = defaultdict(int)
        parent_map: dict[str, str | None] = {}
        depth_map: dict[str, int] = {}

        for stack, count in self._counts.items():
            for i, name in enumerate(stack):
                inclusive[name] += count
                if name not in parent_map:
                    parent_map[name] = stack[i - 1] if i > 0 else None
                    depth_map[name] = i

        records: list[TraceRecord] = []
        for name, count in inclusive.items():
            dur = count * seconds_per_sample
            records.append(
                TraceRecord(
                    qualname=name,
                    filename="<sampled>",
                    lineno=0,
                    start_time=0.0,
                    end_time=dur,
                    depth=depth_map[name],
                    parent_name=parent_map[name],
                )
            )
        return records
