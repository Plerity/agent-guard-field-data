"""Helpers that build a small synthetic tree (config copied from the repository, data invented here)."""

from __future__ import annotations

import csv
from pathlib import Path
import shutil

from agf import data

REPO = Path(__file__).resolve().parents[1]
WEEKS = [f"2026-W{n}" for n in range(38, 49)]  # the fixed window, W38 to W48
PYTEST_GUARD = "check-pytest-interpreter"


def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def family_row(week: str, family: str, n: int, k: int, scope: str = "all") -> list:
    """A weekly_family.csv row; sessions are set to n // 4 and sessions-with-failure to k // 2 (at least 1 when k > 0)."""
    if n < 10:
        return [week, scope, family, *["suppressed"] * 4]
    sessions = max(1, n // 4)
    return [week, scope, family, n, k, sessions, min(k, max(1 if k else 0, k // 2), sessions)]


def make_root(
    tmp: Path,
    family_rows: list[list],
    ledger: list[list] | None = None,
    errors: list[list] | None = None,
    pools: list[list] | None = None,
) -> Path:
    shutil.copytree(REPO / "config", tmp / "config")
    write_csv(tmp / "data" / "weekly_family.csv", data.FAMILY_HEADER, family_rows)
    write_csv(tmp / "data" / "guard_changes.csv", data.LEDGER_HEADER, ledger or [])
    write_csv(tmp / "data" / "weekly_errors.csv", data.ERRORS_HEADER, errors or [])
    write_csv(tmp / "data" / "period_pools.csv", data.POOLS_HEADER, pools or [])
    write_csv(tmp / "data" / "weekly_model_mix.csv", data.MIX_HEADER, [["2026-W40", "opus-5.5", 50]])
    write_csv(tmp / "data" / "models_summary.csv", data.MODELS_HEADER, [])
    write_csv(tmp / "data" / "extraction_counts.csv", data.COUNTS_HEADER, [["data_through_day", "2026-11-29"], ["commands_kept", 1000]])
    return tmp


def step_series(rate_before: tuple[int, int], rate_after: tuple[int, int], change_index: int, family: str = "pytest") -> list[list]:
    """Weekly rows: (k per 1000) before the change week and after; the change week itself gets the 'before' rate."""
    rows = []
    for i, week in enumerate(WEEKS):
        k, n = rate_before if i <= change_index else rate_after
        rows.append(family_row(week, family, n, k))
    return rows
