from __future__ import annotations

from runmap.models import TraceRecord
from runmap.tree import build


def _make_record(
    qualname: str,
    parent: str | None,
    depth: int,
    duration_ms: float,
) -> TraceRecord:
    return TraceRecord(
        qualname=qualname,
        filename="<test>",
        lineno=1,
        start_time=0.0,
        end_time=duration_ms / 1000.0,
        depth=depth,
        parent_name=parent,
    )


def _sample_records() -> list[TraceRecord]:
    # Simulates: main -> load (18ms), main -> process (20ms -> transform 17ms), main -> save (4ms)
    return [
        _make_record("main", None, 0, 42.0),
        _make_record("load", "main", 1, 18.0),
        _make_record("process", "main", 1, 20.0),
        _make_record("transform", "process", 2, 17.0),
        _make_record("save", "main", 1, 4.0),
    ]


def test_root_exists():
    root = build(_sample_records())
    assert root.qualname == "<root>"


def test_top_level_children():
    root = build(_sample_records())
    child_names = {c.qualname for c in root.children}
    assert "main" in child_names


def test_children_sorted_by_total_ms():
    root = build(_sample_records())
    main_node = next(c for c in root.children if c.qualname == "main")
    times = [c.total_ms for c in main_node.children]
    assert times == sorted(times, reverse=True)


def test_transform_is_child_of_process():
    root = build(_sample_records())
    main_node = next(c for c in root.children if c.qualname == "main")
    process_node = next((c for c in main_node.children if c.qualname == "process"), None)
    assert process_node is not None
    child_names = {c.qualname for c in process_node.children}
    assert "transform" in child_names


def test_is_hot_marked():
    # transform has 17ms self out of 42ms total -> ~40% -> hot
    root = build(_sample_records())
    main_node = next(c for c in root.children if c.qualname == "main")
    process_node = next(c for c in main_node.children if c.qualname == "process")
    transform_node = next(c for c in process_node.children if c.qualname == "transform")
    assert transform_node.is_hot


def test_low_self_ms_not_hot():
    # process self_ms = 20 - 17 = 3ms out of 42ms total -> ~7% -> not hot
    root = build(_sample_records())
    main_node = next(c for c in root.children if c.qualname == "main")
    process_node = next(c for c in main_node.children if c.qualname == "process")
    assert not process_node.is_hot


def test_empty_records():
    root = build([])
    assert root.qualname == "<root>"
    assert root.total_ms == 0.0
    assert root.children == []


def test_call_count():
    records = [
        _make_record("foo", None, 0, 10.0),
        _make_record("foo", None, 0, 5.0),
    ]
    root = build(records)
    foo = next(c for c in root.children if c.qualname == "foo")
    assert foo.call_count == 2
    assert abs(foo.total_ms - 15.0) < 0.001
