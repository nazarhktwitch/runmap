from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TraceRecord:
    qualname: str
    filename: str
    lineno: int
    start_time: float  # perf_counter seconds
    end_time: float    # perf_counter seconds
    depth: int
    parent_name: str | None


@dataclass
class CallNode:
    qualname: str
    total_ms: float
    self_ms: float
    call_count: int
    children: list[CallNode] = field(default_factory=list)
    is_hot: bool = False


@dataclass
class DiffResult:
    node_name: str
    old_ms: float
    new_ms: float
    delta_ms: float
    delta_pct: float  # relative to old_ms; inf if old_ms == 0
