from __future__ import annotations

import math

from rich.console import Console
from rich.table import Table

from runmap.models import DiffResult, TraceRecord


def _aggregate(records: list[TraceRecord]) -> dict[str, float]:
    """Sum total_ms per qualname"""
    totals: dict[str, float] = {}
    for r in records:
        ms = (r.end_time - r.start_time) * 1000
        totals[r.qualname] = totals.get(r.qualname, 0.0) + ms
    return totals


def compare(old_records: list[TraceRecord], new_records: list[TraceRecord]) -> list[DiffResult]:
    old = _aggregate(old_records)
    new = _aggregate(new_records)

    all_names = set(old) | set(new)
    results: list[DiffResult] = []

    for name in all_names:
        old_ms = old.get(name, 0.0)
        new_ms = new.get(name, 0.0)
        delta_ms = new_ms - old_ms
        if old_ms == 0:
            delta_pct = math.inf if new_ms > 0 else 0.0
        else:
            delta_pct = (delta_ms / old_ms) * 100

        results.append(DiffResult(
            node_name=name,
            old_ms=old_ms,
            new_ms=new_ms,
            delta_ms=delta_ms,
            delta_pct=delta_pct,
        ))

    # Sort by abs delta descending
    results.sort(key=lambda r: abs(r.delta_ms), reverse=True)
    return results


def render_diff(
    results: list[DiffResult],
    min_delta_ms: float = 0.0,
    no_color: bool = False,
) -> None:
    console = Console(highlight=False, no_color=no_color, legacy_windows=False)

    filtered = [r for r in results if abs(r.delta_ms) >= min_delta_ms]
    if not filtered:
        console.print("[dim]No differences above threshold.[/dim]")
        return

    table = Table(show_header=True, header_style="bold")
    table.add_column("Function", style="", no_wrap=True)
    table.add_column("Old (ms)", justify="right")
    table.add_column("New (ms)", justify="right")
    table.add_column("Delta (ms)", justify="right")

    for r in filtered:
        pct = r.delta_pct
        old_str = f"{r.old_ms:.1f}" if r.old_ms else "-"
        new_str = f"{r.new_ms:.1f}" if r.new_ms else "-"

        if math.isinf(pct) or abs(pct) < 5:
            delta_str = f"{r.delta_ms:+.1f}"
            style = "dim"
        elif r.delta_ms < 0:
            delta_str = f"{r.delta_ms:+.1f} ({pct:+.1f}%)"
            style = "green"
        else:
            delta_str = f"{r.delta_ms:+.1f} ({pct:+.1f}%)"
            style = "red"

        table.add_row(r.node_name, old_str, new_str, f"[{style}]{delta_str}[/{style}]")

    console.print(table)
