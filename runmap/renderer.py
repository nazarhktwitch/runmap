from __future__ import annotations

from rich.console import Console
from rich.tree import Tree

from runmap.models import CallNode

_BAR_CHAR = "\u2588"  # full block
_BAR_MAX = 30


def _bar(fraction: float) -> str:
    count = round(fraction * _BAR_MAX)
    return _BAR_CHAR * count


def _format_ms(ms: float) -> str:
    if ms == 0.0:
        return "0ms"
    if ms < 1.0:
        formatted = f"{ms:.2f}"
        if formatted == "0.00":
            return "<0.01ms"
        return f"{formatted}ms"
    return f"{ms:.0f}ms"


def _add_nodes(
    rich_node: Tree,
    node: CallNode,
    parent_ms: float,
    total_ms: float,
    depth_limit: int | None,
    min_ms: float,
    current_depth: int,
    no_color: bool,
) -> None:
    # Iterative DFS to avoid RecursionError on deep call trees
    stack = [(rich_node, node, parent_ms, current_depth)]

    while stack:
        rich_parent, call_node, p_ms, depth = stack.pop()
        visible = [c for c in call_node.children if c.total_ms >= min_ms]
        hidden = len(call_node.children) - len(visible)

        # Collect children to expand so we can push in reverse order
        to_expand: list[tuple[Tree, CallNode]] = []

        for child in visible:
            fraction = child.total_ms / p_ms if p_ms > 0 else 0
            pct_of_total = child.total_ms / total_ms if total_ms > 0 else 0

            bar = _bar(fraction)
            hot = " :fire:" if child.is_hot else ""
            label = f"{child.qualname}  {_format_ms(child.total_ms)} {bar}{hot}"

            if not no_color and pct_of_total < 0.02:
                label = f"[dim]{label}[/dim]"

            child_node = rich_parent.add(label)

            at_limit = depth_limit is not None and depth >= depth_limit
            if not at_limit and child.children:
                to_expand.append((child_node, child))
            elif at_limit and child.children:
                child_node.add(f"[dim]... {len(child.children)} more[/dim]")

        if hidden:
            rich_parent.add(f"[dim]... {hidden} more (below --min-ms)[/dim]")

        # Push in reverse so first child is processed first (stack is LIFO)
        for rich_child, call_child in reversed(to_expand):
            stack.append((rich_child, call_child, call_child.total_ms, depth + 1))


def render(
    root: CallNode,
    depth_limit: int | None = None,
    min_ms: float = 0.0,
    no_color: bool = False,
) -> None:
    """Render the call tree to stdout using rich"""
    console = Console(highlight=False, no_color=no_color, legacy_windows=False)
    total_ms = root.total_ms

    if total_ms == 0:
        console.print("[dim]No calls recorded.[/dim]")
        return

    tree = Tree(f"[bold]{root.qualname}[/bold]  {_format_ms(total_ms)}")
    _add_nodes(tree, root, total_ms, total_ms, depth_limit, min_ms, 1, no_color)
    console.print(tree)
