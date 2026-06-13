from __future__ import annotations

import json
from pathlib import Path

from runmap.models import TraceRecord


def save(records: list[TraceRecord], path: str | Path) -> None:
    data = [
        {
            "qualname": r.qualname,
            "filename": r.filename,
            "lineno": r.lineno,
            "start_time": r.start_time,
            "end_time": r.end_time,
            "depth": r.depth,
            "parent_name": r.parent_name,
        }
        for r in records
    ]
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")


def load(path: str | Path) -> list[TraceRecord]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(
            f"Trace file not found: {p}\n"
            "Generate one with: python -m runmap script.py --out output.trace"
        )
    data = json.loads(p.read_text(encoding="utf-8"))
    return [
        TraceRecord(
            qualname=d["qualname"],
            filename=d["filename"],
            lineno=d["lineno"],
            start_time=d["start_time"],
            end_time=d["end_time"],
            depth=d["depth"],
            parent_name=d["parent_name"],
        )
        for d in data
    ]
