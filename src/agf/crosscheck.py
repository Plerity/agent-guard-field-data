"""Cross-check of the session-index series against a second, independent per-call record.

The second record (from 2026-11-17) classifies every call itself and says whether the call was blocked by a check
before it ran, and by which kind. This module reads its weekly counts and sets them beside the main series, which
does three things the main series cannot: it shows the two counts of the same family and week side by side, it
separates a guard's own block from a command that ran and failed, and it shows how much of a rise comes from the
host-wide limit on concurrent heavy commands rather than from the guard under study.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from .data import SUPPRESSED, Config, DataError, _all_or_none, _rows, _week, load_family
from .rounding import pct

HEADER = ["week", "family", "calls", "blocked_concurrency_limit", "blocked_other", "errors"]
FAMILIES = ("pytest", "python_c", "make", "npm", "curl", "psql", "all")


def load_crosscheck(root: Path, cfg: Config) -> dict[tuple[str, str], tuple[int, int, int, int] | None]:
    """(week, family) -> (calls, blocked by the concurrency limit, blocked by another check, errors), or None if suppressed."""
    path = root / "data" / "telemetry_crosscheck.csv"
    out: dict[tuple[str, str], tuple[int, int, int, int] | None] = {}
    for line, row in _rows(path, HEADER):
        week = _week(path, line, row[0])
        if row[1] not in FAMILIES:
            raise DataError(f"{path.name} line {line}: unknown family")
        if (week, row[1]) in out:
            raise DataError(f"{path.name} line {line}: duplicate (week, family)")
        nums = _all_or_none(path, line, row[2:])
        if nums is None:
            out[(week, row[1])] = None
            continue
        calls, cl, other, errors = nums
        if calls < cfg.min_cell:
            raise DataError(f"{path.name} line {line}: a cell below the floor is not marked suppressed")
        if cl + other + errors > calls:
            raise DataError(f"{path.name} line {line}: counts contradict each other")
        out[(week, row[1])] = (calls, cl, other, errors)
    return out


def crosscheck_table(root: Path, cfg: Config) -> str:
    path = root / "data" / "telemetry_crosscheck.csv"
    if not path.is_file():
        return "This tree holds no cross-check file."
    tel = load_crosscheck(root, cfg)
    main = load_family(root, cfg)
    header = [
        "week", "family", "index: commands", "index: failures", "telemetry: calls",
        "blocked by the concurrency limit", "blocked by other checks", "errors",
        "rate (blocks and errors)", "rate without the concurrency-limit blocks", "errors among calls no check blocked",
    ]  # fmt: skip
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for family in FAMILIES:
        name = cfg.families[family]["label"]
        for week in sorted({w for w, f in tel if f == family}):
            cell = tel[(week, family)]
            obs = main.get(("all", family), {}).get(week)
            idx = (str(obs.n), str(obs.k)) if obs else (SUPPRESSED, SUPPRESSED)
            if cell is None:
                lines.append("| " + " | ".join([week, name, *idx, SUPPRESSED, "-", "-", "-", "-", "-", "-"]) + " |")
                continue
            calls, cl, other, errors = cell
            ran = calls - cl
            unblocked = calls - cl - other
            rate = pct(Fraction(cl + other + errors, calls))
            rate_wo = pct(Fraction(other + errors, ran)) if ran else "-"
            err_rate = pct(Fraction(errors, unblocked)) if unblocked else "-"
            lines.append(
                "| " + " | ".join([week, name, *idx, str(calls), str(cl), str(other), str(errors), f"{rate}%", f"{rate_wo}%", f"{err_rate}%"]) + " |"
            )
    return "\n".join(lines)
