"""Loading and strict validation of the data files and the analysis configuration.

Every loader refuses a file that breaks its documented shape: an unknown family, scope or guard, a week that is
not an ISO week, a cell below the publication floor that is not marked suppressed, a count that exceeds its
denominator, a cell that is half suppressed. A refused file raises `DataError` with the file name and line.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
import json
from pathlib import Path
import re

SUPPRESSED = "suppressed"
_WEEK = re.compile(r"^20\d\d-W(0[1-9]|[1-4]\d|5[0-3])$")
_CELL = re.compile(r"^[A-Za-z0-9_.\-]+$")
_COUNT = re.compile(r"^\d+$")

FAMILY_HEADER = ["week", "scope", "family", "commands", "failures", "sessions", "sessions_with_failure"]
ERRORS_HEADER = ["week", "errors", "guard_blocks", "file_not_found"]
LEDGER_HEADER = ["guard_id", "week", "kind", "changed_lines"]
MIX_HEADER = ["week", "model_group", "share_pct"]
MODELS_HEADER = [
    "model_group", "sessions", "first_week", "last_week",
    "tool_calls_p25", "tool_calls_median", "tool_calls_p75",
    "turns_p25", "turns_median", "turns_p75",
    "output_tokens_p25", "output_tokens_median", "output_tokens_p75",
    "cost_usd_p25", "cost_usd_median", "cost_usd_p75",
]  # fmt: skip
COUNTS_HEADER = ["item", "count"]
POOLS_HEADER = ["first_week", "last_week", "scope", "family", "commands", "failures", "sessions", "sessions_with_failure"]


class DataError(ValueError):
    """A data or configuration file broke its documented shape."""


@dataclass(frozen=True)
class Obs:
    """One usable (not suppressed) week of one series: n trials, k of them failures; sessions when known."""

    n: int
    k: int
    sn: int | None = None
    sk: int | None = None


@dataclass(frozen=True)
class Change:
    guard: str
    week: str
    kind: str
    lines: int


@dataclass(frozen=True)
class Config:
    raw: dict
    first_week: str
    fixed_through: str
    confirmation_weeks: tuple[str, ...]
    errors_first_week: str
    min_cell: int
    min_side_weeks: int
    scopes: tuple[str, ...]
    families: dict[str, dict]
    guards: dict[str, dict]
    models: dict[str, str]


def load_config(root: Path) -> Config:
    path = root / "config" / "analysis.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise DataError(f"{path.name}: cannot read ({type(exc).__name__})") from exc
    try:
        w = raw["window"]
        cfg = Config(
            raw=raw,
            first_week=w["first_week"],
            fixed_through=w["fixed_through_week"],
            confirmation_weeks=tuple(w["confirmation_weeks"]),
            errors_first_week=w["errors_first_week"],
            min_cell=int(raw["min_cell"]),
            min_side_weeks=int(raw["min_side_weeks"]),
            scopes=tuple(raw["scopes"]),
            families=dict(raw["families"]),
            guards=dict(raw["guards"]),
            models=dict(raw["models"]),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise DataError(f"{path.name}: missing or malformed key ({type(exc).__name__})") from exc
    for week in (cfg.first_week, cfg.fixed_through, cfg.errors_first_week, *cfg.confirmation_weeks):
        if not _WEEK.fullmatch(week):
            raise DataError(f"{path.name}: not an ISO week: {week[:12]}")
    if cfg.min_cell < 1 or cfg.min_side_weeks < 1:
        raise DataError(f"{path.name}: min_cell and min_side_weeks must be at least 1")
    for gid, guard in cfg.guards.items():
        if guard.get("series") not in ("family", "errors"):
            raise DataError(f"{path.name}: guard {gid}: series must be 'family' or 'errors'")
        for fam in guard.get("families", []):
            if fam not in cfg.families:
                raise DataError(f"{path.name}: guard {gid} names an unknown family")
    return cfg


def _rows(path: Path, header: list[str]) -> list[tuple[int, list[str]]]:
    try:
        with path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
    except (OSError, UnicodeDecodeError) as exc:
        raise DataError(f"{path.name}: cannot read ({type(exc).__name__})") from exc
    if not rows or rows[0] != header:
        raise DataError(f"{path.name}: header is not the documented one")
    out = []
    for i, row in enumerate(rows[1:], start=2):
        if len(row) != len(header):
            raise DataError(f"{path.name} line {i}: expected {len(header)} cells, found {len(row)}")
        for cell in row:
            if not _CELL.fullmatch(cell):
                raise DataError(f"{path.name} line {i}: a cell holds characters outside letters, digits, '_', '.', '-'")
        out.append((i, row))
    return out


def _count(path: Path, line: int, cell: str) -> int:
    if not _COUNT.fullmatch(cell):
        raise DataError(f"{path.name} line {line}: expected a whole number")
    return int(cell)


def _week(path: Path, line: int, cell: str) -> str:
    if not _WEEK.fullmatch(cell):
        raise DataError(f"{path.name} line {line}: not an ISO week")
    return cell


def _all_or_none(path: Path, line: int, cells: list[str]) -> list[int] | None:
    """Numeric cells of a row: all numbers, or all 'suppressed'. Anything else is refused."""
    flags = [c == SUPPRESSED for c in cells]
    if all(flags):
        return None
    if any(flags):
        raise DataError(f"{path.name} line {line}: some cells suppressed and some not")
    return [_count(path, line, c) for c in cells]


def load_family(root: Path, cfg: Config) -> dict[tuple[str, str], dict[str, Obs]]:
    """(scope, family) -> {week: Obs} for the weeks that are not suppressed."""
    path = root / "data" / "weekly_family.csv"
    out: dict[tuple[str, str], dict[str, Obs]] = {}
    seen: set[tuple[str, str, str]] = set()
    for line, row in _rows(path, FAMILY_HEADER):
        week, scope, family = _week(path, line, row[0]), row[1], row[2]
        if scope not in cfg.scopes:
            raise DataError(f"{path.name} line {line}: unknown scope")
        if family not in cfg.families:
            raise DataError(f"{path.name} line {line}: unknown family")
        if (week, scope, family) in seen:
            raise DataError(f"{path.name} line {line}: duplicate (week, scope, family)")
        seen.add((week, scope, family))
        nums = _all_or_none(path, line, row[3:])
        series = out.setdefault((scope, family), {})
        if nums is None:
            continue
        commands, failures, sessions, sess_fail = nums
        if commands < cfg.min_cell:
            raise DataError(f"{path.name} line {line}: a cell below the floor of {cfg.min_cell} commands is not marked suppressed")
        if failures > commands or sess_fail > sessions or sessions > commands or sess_fail > failures or sessions < 1:
            raise DataError(f"{path.name} line {line}: counts contradict each other")
        series[week] = Obs(n=commands, k=failures, sn=sessions, sk=sess_fail)
    return out


def load_pools(root: Path, cfg: Config) -> dict[tuple[str, str, str, str], Obs]:
    """(first week, last week, scope, family) -> Obs pooled over those weeks, for the cells that are not suppressed.

    A pool is published for each side of every guard change inside the fixed window (the change week dropped) and
    for the confirmation weeks. It is the fallback when weekly cells are suppressed.
    """
    path = root / "data" / "period_pools.csv"
    out: dict[tuple[str, str, str, str], Obs] = {}
    for line, row in _rows(path, POOLS_HEADER):
        first, last = _week(path, line, row[0]), _week(path, line, row[1])
        scope, family = row[2], row[3]
        if first > last:
            raise DataError(f"{path.name} line {line}: first week is after last week")
        if scope not in cfg.scopes or family not in cfg.families:
            raise DataError(f"{path.name} line {line}: unknown scope or family")
        if (first, last, scope, family) in out:
            raise DataError(f"{path.name} line {line}: duplicate pool")
        nums = _all_or_none(path, line, row[4:])
        if nums is None:
            continue
        commands, failures, sessions, sess_fail = nums
        if commands < cfg.min_cell:
            raise DataError(f"{path.name} line {line}: a cell below the floor of {cfg.min_cell} commands is not marked suppressed")
        if failures > commands or sess_fail > sessions or sess_fail > failures or sessions < 1:
            raise DataError(f"{path.name} line {line}: counts contradict each other")
        out[(first, last, scope, family)] = Obs(n=commands, k=failures, sn=sessions, sk=sess_fail)
    return out


def load_errors(root: Path, cfg: Config) -> dict[str, Obs]:
    """week -> Obs for the wrong-folder series: file-not-found errors out of non-guard-block errors."""
    path = root / "data" / "weekly_errors.csv"
    out: dict[str, Obs] = {}
    seen: set[str] = set()
    for line, row in _rows(path, ERRORS_HEADER):
        week = _week(path, line, row[0])
        if week in seen:
            raise DataError(f"{path.name} line {line}: duplicate week")
        seen.add(week)
        nums = _all_or_none(path, line, row[1:])
        if nums is None:
            continue
        errors, blocks, not_found = nums
        if errors < cfg.min_cell:
            raise DataError(f"{path.name} line {line}: a cell below the floor of {cfg.min_cell} is not marked suppressed")
        denominator = errors - blocks
        if blocks > errors or not_found > denominator:
            raise DataError(f"{path.name} line {line}: counts contradict each other")
        if denominator >= cfg.min_cell:
            out[week] = Obs(n=denominator, k=not_found)
    return out


def load_ledger(root: Path, cfg: Config) -> list[Change]:
    path = root / "data" / "guard_changes.csv"
    out = []
    for line, row in _rows(path, LEDGER_HEADER):
        if row[0] not in cfg.guards:
            raise DataError(f"{path.name} line {line}: unknown guard")
        if row[2] not in ("added", "changed"):
            raise DataError(f"{path.name} line {line}: kind must be 'added' or 'changed'")
        out.append(Change(row[0], _week(path, line, row[1]), row[2], _count(path, line, row[3])))
    return out


def load_mix(root: Path, cfg: Config) -> dict[tuple[str, str], int | None]:
    """(week, model group) -> share of that week's commands in whole percent, or None if suppressed.

    Shares, not counts: a count per group would add up to the week's total and give a hidden family cell away.
    """
    path = root / "data" / "weekly_model_mix.csv"
    out: dict[tuple[str, str], int | None] = {}
    for line, row in _rows(path, MIX_HEADER):
        week = _week(path, line, row[0])
        if row[2] == SUPPRESSED:
            out[(week, row[1])] = None
        else:
            share = _count(path, line, row[2])
            if share > 100:
                raise DataError(f"{path.name} line {line}: a share above 100")
            out[(week, row[1])] = share
    return out


def load_models(root: Path, cfg: Config) -> list[dict[str, str]]:
    path = root / "data" / "models_summary.csv"
    out = []
    for line, row in _rows(path, MODELS_HEADER):
        rec = dict(zip(MODELS_HEADER, row, strict=True))
        if rec["model_group"] not in cfg.models:
            raise DataError(f"{path.name} line {line}: unknown model group")
        if rec["sessions"] != SUPPRESSED and int(_count(path, line, rec["sessions"])) < cfg.min_cell:
            raise DataError(f"{path.name} line {line}: a group below the floor is not marked suppressed")
        out.append(rec)
    return out


def load_counts(root: Path) -> dict[str, str]:
    path = root / "data" / "extraction_counts.csv"
    return {row[0]: row[1] for _, row in _rows(path, COUNTS_HEADER)}


def check_tree(root: Path) -> list[str]:
    """Run every loader. Returns a list of one-line summaries; raises DataError on the first broken file."""
    cfg = load_config(root)
    fam = load_family(root, cfg)
    err = load_errors(root, cfg)
    led = load_ledger(root, cfg)
    mix = load_mix(root, cfg)
    models = load_models(root, cfg)
    counts = load_counts(root)
    pools = load_pools(root, cfg)
    usable = sum(len(v) for v in fam.values())
    return [
        f"config: {len(cfg.families)} families, {len(cfg.guards)} guards, floor {cfg.min_cell}",
        f"weekly_family.csv: {usable} usable family-week cells in {len(fam)} series",
        f"period_pools.csv: {len(pools)} usable pooled cells",
        f"weekly_errors.csv: {len(err)} usable weeks",
        f"guard_changes.csv: {len(led)} changes",
        f"weekly_model_mix.csv: {len(mix)} cells",
        f"models_summary.csv: {len(models)} groups",
        f"extraction_counts.csv: data through {counts.get('data_through_day', '?')}",
    ]
