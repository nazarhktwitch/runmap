from __future__ import annotations

import argparse
import runpy
import sys
import traceback as tb
from pathlib import Path

from runmap import __version__
from runmap import exporter, diff as diff_mod
from runmap.tracer import Tracer
from runmap.tree import build
from runmap.renderer import render


def _run_script(script: str, args: list[str]) -> None:
    """Execute target script in its own namespace, replacing sys.argv"""
    script_path = Path(script).resolve()
    if not script_path.exists():
        sys.exit(f"runmap: file not found: {script}")

    sys.argv = [str(script_path)] + args
    sys.path.insert(0, str(script_path.parent))
    runpy.run_path(str(script_path), run_name="__main__")


def _build_run_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="runmap",
        description="Visualize Python function call trees with timing",
    )
    p.add_argument("--version", action="version", version=f"runmap {__version__}")
    p.add_argument("--no-color", action="store_true", help="Disable rich styling")
    p.add_argument("--depth", type=int, default=None, metavar="INT",
                   help="Max tree depth (default: unlimited)")
    p.add_argument("--min-ms", type=float, default=0.0, metavar="MS",
                   help="Hide nodes below this threshold in ms (default: 0)")
    p.add_argument("--sample", action="store_true",
                   help="Use signal-based sampler instead of sys.settrace (Unix only)")
    p.add_argument("--out", default=None, metavar="FILE",
                   help="Save .trace JSON to file")
    p.add_argument("script", help="Path to script to profile")
    p.add_argument("script_args", nargs=argparse.REMAINDER,
                   help="Arguments passed to the script")
    return p


def _build_diff_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="runmap diff",
        description="Compare two .trace files",
    )
    p.add_argument("a", metavar="A.trace")
    p.add_argument("b", metavar="B.trace")
    p.add_argument("--min-delta-ms", type=float, default=0.0, metavar="MS",
                   help="Hide entries with |delta| below this value (default: 0)")
    p.add_argument("--no-color", action="store_true", help="Disable rich styling")
    return p


def _cmd_run(args: argparse.Namespace) -> None:
    if args.sample:
        if sys.platform == "win32":
            sys.exit(
                "runmap: --sample is not available on Windows. "
                "signal.setitimer is Unix-only. Use the default tracer mode."
            )
        from runmap.sampler import Sampler
        sampler = Sampler()
        sampler.start()
        exc_info = None
        try:
            _run_script(args.script, args.script_args)
        except SystemExit:
            raise
        except Exception:
            exc_info = sys.exc_info()
        finally:
            sampler.stop()
        records = sampler.to_records()
    else:
        tracer = Tracer()
        tracer.start()
        exc_info = None
        try:
            _run_script(args.script, args.script_args)
        except SystemExit:
            raise
        except Exception:
            exc_info = sys.exc_info()
        finally:
            tracer.stop()
        records = tracer.records

    root = build(records)
    render(
        root,
        depth_limit=args.depth,
        min_ms=args.min_ms,
        no_color=args.no_color,
    )

    if args.out:
        exporter.save(records, args.out)

    if exc_info is not None:
        # Re-raise with original traceback after showing the partial tree
        raise exc_info[1].with_traceback(exc_info[2])


def _cmd_diff(args: argparse.Namespace) -> None:
    old_records = exporter.load(args.a)
    new_records = exporter.load(args.b)
    results = diff_mod.compare(old_records, new_records)
    diff_mod.render_diff(results, min_delta_ms=args.min_delta_ms, no_color=args.no_color)


def main() -> None:
    # Ensure stdout uses UTF-8 regardless of the system codepage (e.g. CP1251 on Windows)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    argv = sys.argv[1:]

    # Detect diff subcommand before handing to argparse so that a script path
    # like "example.py" is never mistaken for an invalid subcommand choice
    if argv and argv[0] == "diff":
        parser = _build_diff_parser()
        args = parser.parse_args(argv[1:])
        _cmd_diff(args)
        return

    # Handle --version / --help with no script given
    if not argv or argv == ["--version"]:
        parser = _build_run_parser()
        parser.parse_args(argv)  # prints version or help and exits
        return

    parser = _build_run_parser()
    args = parser.parse_args(argv)
    _cmd_run(args)


if __name__ == "__main__":
    main()
