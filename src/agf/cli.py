"""Command line: `agf check | report | placebo | demo`. Reads files under --root and writes only where told to."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

from . import __version__, crosscheck, privacy
from . import demo as demo_mod
from . import report as rp
from .data import DataError, check_tree, load_config

EXIT_OK = 0
EXIT_ERROR = 2


def _root(arg: str | None) -> Path:
    """The folder holding config/ and data/: --root, else the current folder, else the checkout the package sits in."""
    candidates = [Path(arg)] if arg else [Path.cwd(), Path(__file__).resolve().parents[2]]
    for cand in candidates:
        if (cand / "config" / "analysis.json").is_file():
            return cand
    raise DataError("no config/analysis.json found: run from the repository folder or pass --root")


def _build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="agf", description="Weekly failure rates of an agent's shell commands around dated guard changes.")
    ap.add_argument("--version", action="version", version=f"agf {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--root", help="folder holding config/ and data/ (default: current folder)")

    p = sub.add_parser("check", help="validate every data file and the configuration")
    common(p)

    p = sub.add_parser("report", help="print the tables; --write DIR stores the results files")
    common(p)
    p.add_argument("--scope", default="all", help="'all' (every session) or 'opus_5_5' (default: all)")
    p.add_argument("--weekly", metavar="FAMILY", help="print the week-by-week table of one family (or 'wrong_folder')")
    p.add_argument("--models", action="store_true", help="print the per-model-generation appendix")
    p.add_argument("--mix", action="store_true", help="print the weekly share of commands per model generation")
    p.add_argument("--crosscheck", action="store_true", help="print the session-index counts beside the per-call hook telemetry")
    p.add_argument("--write", metavar="DIR", help="write steps.csv, controls.csv, weekly_rates.csv, REPORT.md (and confirmation.csv) to DIR")

    p = sub.add_parser("placebo", help="print the step at every cutover week for one guard and family")
    common(p)
    p.add_argument("--guard", required=True)
    p.add_argument("--family", required=True)
    p.add_argument("--scope", default="all")
    p.add_argument("--week", help="the change week, when the guard changed more than once")

    p = sub.add_parser("demo", help="short console walk-through; --replay prints the stored copy without reading data")
    common(p)
    p.add_argument("--replay", action="store_true")
    p.add_argument("--pause", type=float, default=0.0, help="seconds to wait between sections (for a screen recording)")
    return ap


def _report(args: argparse.Namespace, root: Path) -> int:
    res = rp.compute(root)
    if args.scope not in res.cfg.scopes:
        raise DataError(f"unknown scope; choose one of {', '.join(res.cfg.scopes)}")
    if args.write:
        out_dir = Path(args.write)
        out_dir = out_dir if out_dir.is_absolute() else Path.cwd() / out_dir
        for path in rp.write_results(root, out_dir):
            print(f"wrote {path.name}")
        demo_path = out_dir / demo_mod.REPLAY_FILE.name
        demo_path.write_text(demo_mod.render(root), encoding="utf-8")
        print(f"wrote {demo_path.name}")
        return EXIT_OK
    if args.weekly:
        if args.weekly != "wrong_folder" and args.weekly not in res.cfg.families:
            raise DataError("unknown family")
        print(rp.weekly_table(res, args.weekly, args.scope))
        return EXIT_OK
    if args.models:
        print(rp.models_table(root))
        return EXIT_OK
    if args.mix:
        print(rp.mix_table(root))
        return EXIT_OK
    if args.crosscheck:
        print(crosscheck.crosscheck_table(root, res.cfg))
        return EXIT_OK
    print(rp.full_report(root, res))
    for sentence in rp.step_sentences(res, args.scope):
        print("-", sentence)
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        root = _root(getattr(args, "root", None))
        if args.cmd == "check":
            for line in check_tree(root):
                print(line)
            if (root / "data" / "telemetry_crosscheck.csv").is_file():
                print(f"telemetry_crosscheck.csv: {len(crosscheck.load_crosscheck(root, load_config(root)))} cells")
            exposed = privacy.recoverable(root, load_config(root))
            if exposed:
                for line in exposed:
                    print(line, file=sys.stderr)
                raise DataError(f"{len(exposed)} suppressed command count(s) can be recovered from the published sums")
            print("privacy: no suppressed command count is fixed by the weekly all rows and the period pools (linear and bounds checks)")
            print("ok")
            return EXIT_OK
        if args.cmd == "report":
            return _report(args, root)
        if args.cmd == "placebo":
            res = rp.compute(root)
            if args.guard not in res.cfg.guards:
                raise DataError(f"unknown guard; choose one of {', '.join(res.cfg.guards)}")
            if args.family != "wrong_folder" and args.family not in res.cfg.families:
                raise DataError("unknown family")
            if args.scope not in res.cfg.scopes:
                raise DataError(f"unknown scope; choose one of {', '.join(res.cfg.scopes)}")
            print(rp.placebo_table(res, args.guard, args.family, args.scope, args.week))
            return EXIT_OK
        if args.cmd == "demo":
            return demo_mod.run(root, replay=args.replay, pause=args.pause)
    except DataError as exc:
        print(f"agf: {exc}", file=sys.stderr)
        return EXIT_ERROR
    except BrokenPipeError:  # before OSError, which it is a kind of: a closed pipe ends quietly
        try:  # the interpreter would otherwise report the failed flush of standard output at exit
            os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        except (OSError, ValueError, AttributeError):
            pass
        return EXIT_OK
    except OSError as exc:
        print(f"agf: cannot read or write a file ({type(exc).__name__})", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_ERROR
