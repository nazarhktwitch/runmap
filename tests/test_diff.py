from __future__ import annotations

import io
import math

from rich.console import Console

from runmap.models import TraceRecord
from runmap.diff import compare, render_diff


def _record(qualname: str, duration_ms: float) -> TraceRecord:
    return TraceRecord(
        qualname=qualname,
        filename="<test>",
        lineno=1,
        start_time=0.0,
        end_time=duration_ms / 1000.0,
        depth=0,
        parent_name=None,
    )


def _old() -> list[TraceRecord]:
    return [
        _record("fast_fn", 10.0),
        _record("slow_fn", 50.0),
        _record("stable_fn", 20.0),
    ]


def _new() -> list[TraceRecord]:
    return [
        _record("fast_fn", 5.0),   # faster -> green
        _record("slow_fn", 80.0),  # slower -> red
        _record("stable_fn", 21.0),  # <5% change -> dim
        _record("added_fn", 15.0),   # new -> inf pct -> dim
    ]


def test_delta_ms():
    results = compare(_old(), _new())
    slow = next(r for r in results if r.node_name == "slow_fn")
    assert abs(slow.delta_ms - 30.0) < 0.01


def test_delta_pct():
    results = compare(_old(), _new())
    fast = next(r for r in results if r.node_name == "fast_fn")
    assert abs(fast.delta_pct - (-50.0)) < 0.01  # 5ms vs 10ms = -50%


def test_faster_negative_delta():
    results = compare(_old(), _new())
    fast = next(r for r in results if r.node_name == "fast_fn")
    assert fast.delta_ms < 0


def test_slower_positive_delta():
    results = compare(_old(), _new())
    slow = next(r for r in results if r.node_name == "slow_fn")
    assert slow.delta_ms > 0


def test_new_only_node():
    results = compare(_old(), _new())
    added = next(r for r in results if r.node_name == "added_fn")
    assert added.old_ms == 0.0
    assert added.new_ms > 0
    assert math.isinf(added.delta_pct)


def test_missing_in_new():
    results = compare(_old(), [])
    for r in results:
        assert r.new_ms == 0.0
        assert r.delta_ms < 0


def test_sorted_by_abs_delta():
    results = compare(_old(), _new())
    deltas = [abs(r.delta_ms) for r in results]
    assert deltas == sorted(deltas, reverse=True)


def _capture_diff(results, **kwargs) -> str:
    buf = io.StringIO()
    console = Console(file=buf, highlight=False, no_color=True)

    import runmap.diff as diff_mod
    orig = diff_mod.Console

    class _FakeConsole:
        def __init__(self, **_):
            pass
        def print(self, *args, **kw):
            console.print(*args, **kw)

    diff_mod.Console = _FakeConsole
    try:
        render_diff(results, **kwargs)
    finally:
        diff_mod.Console = orig

    return buf.getvalue()


def test_render_diff_contains_names():
    results = compare(_old(), _new())
    out = _capture_diff(results, no_color=True)
    for name in ("fast_fn", "slow_fn", "stable_fn", "added_fn"):
        assert name in out


def test_min_delta_ms_filters():
    results = compare(_old(), _new())
    # stable_fn delta is ~1ms; filter at 10ms should hide it
    out = _capture_diff(results, min_delta_ms=10.0, no_color=True)
    assert "stable_fn" not in out


def test_empty_after_filter():
    results = compare(_old(), _old())  # identical -> all deltas 0
    out = _capture_diff(results, min_delta_ms=1.0, no_color=True)
    assert "No differences" in out
