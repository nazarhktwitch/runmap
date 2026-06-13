from __future__ import annotations

import sys
import threading
from time import perf_counter
from types import FrameType
from typing import Any

from runmap.models import TraceRecord

# Modules whose frames we never want to record
_SKIP_PREFIXES = ("runmap.", "importlib.", "_frozen_importlib")


def _qualname(frame: FrameType) -> str:
    code = frame.f_code
    # f_qualname is available from Python 3.3 on the code object as co_qualname (3.11+)
    # fall back to co_name for older 3.10
    name = getattr(code, "co_qualname", None) or code.co_name
    mod = frame.f_globals.get("__name__") or ""
    return f"{mod}.{name}" if mod else name


def _should_skip(frame: FrameType) -> bool:
    mod = frame.f_globals.get("__name__") or ""
    return any(mod.startswith(p) for p in _SKIP_PREFIXES)


class Tracer:
    """sys.settrace-based call interceptor, thread-safe via threading.local"""

    def __init__(self) -> None:
        self._local = threading.local()
        self._records: list[TraceRecord] = []
        self._lock = threading.Lock()

    @property
    def _stack(self) -> list[tuple[str, str, int, float]]:
        if not hasattr(self._local, "stack"):
            self._local.stack = []
        return self._local.stack

    def _hook(self, frame: FrameType, event: str, arg: Any) -> Any:
        if _should_skip(frame):
            return self._hook

        if event == "call":
            qn = _qualname(frame)
            self._stack.append((qn, frame.f_code.co_filename, frame.f_lineno, perf_counter()))
            return self._hook

        if event == "return" and self._stack:
            qn, filename, lineno, t0 = self._stack.pop()
            depth = len(self._stack)
            parent_name = self._stack[-1][0] if self._stack else None
            record = TraceRecord(
                qualname=qn,
                filename=filename,
                lineno=lineno,
                start_time=t0,
                end_time=perf_counter(),
                depth=depth,
                parent_name=parent_name,
            )
            with self._lock:
                self._records.append(record)

        return self._hook

    def start(self) -> None:
        self._local.stack = []
        sys.settrace(self._hook)
        threading.settrace(self._hook)

    def stop(self) -> None:
        sys.settrace(None)
        threading.settrace(None)

    @property
    def records(self) -> list[TraceRecord]:
        with self._lock:
            return list(self._records)
