from __future__ import annotations

from runmap.tracer import Tracer


def _outer():
    return _inner()


def _inner():
    return 42


def test_records_captured():
    tracer = Tracer()
    tracer.start()
    _outer()
    tracer.stop()

    records = tracer.records
    qualnames = [r.qualname for r in records]

    # Both functions must appear
    assert any("_inner" in q for q in qualnames)
    assert any("_outer" in q for q in qualnames)


def test_record_fields():
    tracer = Tracer()
    tracer.start()
    _inner()
    tracer.stop()

    records = tracer.records
    inner_records = [r for r in records if "_inner" in r.qualname]
    assert inner_records, "Expected at least one record for _inner"

    rec = inner_records[0]
    assert rec.filename.endswith("test_tracer.py")
    assert rec.lineno > 0
    assert rec.end_time >= rec.start_time
    assert rec.depth >= 0


def test_parent_child_linkage():
    tracer = Tracer()
    tracer.start()
    _outer()
    tracer.stop()

    records = tracer.records
    inner = next((r for r in records if "_inner" in r.qualname), None)
    assert inner is not None
    assert inner.parent_name is not None
    assert "_outer" in inner.parent_name


def test_no_runmap_frames():
    tracer = Tracer()
    tracer.start()
    _inner()
    tracer.stop()

    for rec in tracer.records:
        assert not rec.qualname.startswith("runmap."), (
            f"runmap internal frame leaked into records: {rec.qualname}"
        )


def test_depth_increases_with_nesting():
    tracer = Tracer()
    tracer.start()
    _outer()
    tracer.stop()

    records = tracer.records
    outer_rec = next((r for r in records if "_outer" in r.qualname), None)
    inner_rec = next((r for r in records if "_inner" in r.qualname), None)

    assert outer_rec is not None
    assert inner_rec is not None
    assert inner_rec.depth > outer_rec.depth
