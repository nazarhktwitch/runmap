from __future__ import annotations

from collections import defaultdict

from runmap.models import CallNode, TraceRecord


def build(records: list[TraceRecord]) -> CallNode:
    """
    Convert a flat list of TraceRecord into a CallNode tree

    Returns a synthetic <root> node whose children are the top-level calls
    """
    if not records:
        return CallNode(qualname="<root>", total_ms=0.0, self_ms=0.0, call_count=0)

    # Group records by qualname to detect recursion and merge call counts
    # We'll reconstruct the tree by walking records in emission order (deepest first,
    # since "return" events fire innermost first)

    # Build a working set of nodes keyed by qualname
    node_map: dict[str, CallNode] = {}
    children_of: dict[str | None, list[str]] = defaultdict(list)

    # Track which qualnames appear as ancestors of a given call (for recursion detection)
    # We process records sorted by depth descending so children are handled before parents
    sorted_records = sorted(records, key=lambda r: r.depth, reverse=True)

    for rec in sorted_records:
        duration_ms = (rec.end_time - rec.start_time) * 1000

        if rec.qualname not in node_map:
            node_map[rec.qualname] = CallNode(
                qualname=rec.qualname,
                total_ms=0.0,
                self_ms=0.0,
                call_count=0,
            )
        node = node_map[rec.qualname]
        node.total_ms += duration_ms
        node.call_count += 1

        # Skip recursive frames: if this qualname already appears as its own ancestor
        # in the same call chain, don't register a child edge again
        if rec.parent_name != rec.qualname:
            key = (rec.parent_name, rec.qualname)
            if rec.qualname not in children_of[rec.parent_name]:
                children_of[rec.parent_name].append(rec.qualname)

    # Only count edges where the parent is a real node (not None)
    all_children: set[str] = set()
    for parent_name, child_names in children_of.items():
        if parent_name is not None:
            all_children.update(child_names)

    # Compute self_ms for every node: total_ms minus the sum of direct children
    # This covers both interior nodes (whose children appear in children_of)
    # and leaf nodes (which never appear as a parent key)
    for qn, node in node_map.items():
        child_names = children_of.get(qn, [])
        children_total = sum(node_map[c].total_ms for c in child_names if c in node_map)
        node.self_ms = max(0.0, node.total_ms - children_total)

    # Wire up children lists and sort by total_ms descending
    for qn, node in node_map.items():
        child_names = children_of.get(qn, [])
        node.children = sorted(
            [node_map[c] for c in child_names if c in node_map],
            key=lambda n: n.total_ms,
            reverse=True,
        )

    root_children = sorted(
        [node_map[qn] for qn in node_map if qn not in all_children],
        key=lambda n: n.total_ms,
        reverse=True,
    )
    root_total = sum(n.total_ms for n in root_children)

    # Mark hot nodes: self_ms > 20% of wall-clock time (root total)
    hot_threshold = root_total * 0.20
    for node in node_map.values():
        node.is_hot = node.self_ms > hot_threshold

    # Build root
    root = CallNode(
        qualname="<root>",
        total_ms=root_total,
        self_ms=0.0,
        call_count=1,
        children=root_children,
    )
    _break_cycles(root)
    return root


def _break_cycles(root: CallNode) -> None:
    """Remove circular references caused by mutual recursion"""
    visited: set[str] = {root.qualname}
    stack = [root]
    while stack:
        node = stack.pop()
        node.children = [c for c in node.children if c.qualname not in visited]
        for child in node.children:
            visited.add(child.qualname)
        stack.extend(reversed(node.children))
