from __future__ import annotations

import io

from rich.console import Console

from runmap.models import CallNode
from runmap.renderer import render


def _capture(root: CallNode, **kwargs) -> str:
    """Render to a string by monkey-patching Console output"""
    buf = io.StringIO()
    console = Console(file=buf, highlight=False, no_color=True)

    # Patch render to use our console
    import runmap.renderer as renderer_mod
    orig = renderer_mod.Console

    class _FakeConsole:
        def __init__(self, **_):
            pass
        def print(self, *args, **kw):
            console.print(*args, **kw)

    renderer_mod.Console = _FakeConsole
    try:
        render(root, **kwargs)
    finally:
        renderer_mod.Console = orig

    return buf.getvalue()


def _build_tree() -> CallNode:
    transform = CallNode("transform", total_ms=17.0, self_ms=17.0, call_count=1, is_hot=True)
    process = CallNode("process", total_ms=20.0, self_ms=3.0, call_count=1, children=[transform])
    load = CallNode("load", total_ms=18.0, self_ms=18.0, call_count=1)
    save = CallNode("save", total_ms=4.0, self_ms=4.0, call_count=1)
    main = CallNode("main", total_ms=42.0, self_ms=0.0, call_count=1, children=[process, load, save])
    root = CallNode("<root>", total_ms=42.0, self_ms=0.0, call_count=1, children=[main])
    return root


def test_qualnames_present():
    out = _capture(_build_tree(), no_color=True)
    for name in ("main", "load", "process", "transform", "save"):
        assert name in out, f"Expected '{name}' in renderer output"


def test_ms_labels_present():
    out = _capture(_build_tree(), no_color=True)
    assert "ms" in out


def test_depth_limit_truncates():
    out = _capture(_build_tree(), depth_limit=1, no_color=True)
    # transform is at depth 2 under root -> should not appear
    assert "transform" not in out
    assert "more" in out  # hint shown


def test_min_ms_filters():
    out = _capture(_build_tree(), min_ms=10.0, no_color=True)
    # save is 4ms -> below threshold -> filtered out
    assert "save" not in out


def test_empty_tree():
    root = CallNode("<root>", total_ms=0.0, self_ms=0.0, call_count=0)
    out = _capture(root, no_color=True)
    assert "No calls recorded" in out
