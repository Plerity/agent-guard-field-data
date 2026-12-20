from pathlib import Path

import pytest

from agf import data
from agf.data import DataError

from .support import REPO, WEEKS, family_row, make_root, write_csv


def good_rows() -> list[list]:
    return [family_row(w, "pytest", 100, 10) for w in WEEKS] + [family_row(w, "make", 400, 8) for w in WEEKS]


def test_a_valid_tree_loads(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows())
    lines = data.check_tree(root)
    assert any("weekly_family.csv: 22 usable" in line for line in lines)


def test_suppressed_cells_are_dropped_not_zeroed(tmp_path: Path) -> None:
    rows = good_rows() + [family_row("2026-W38", "curl", 5, 1)]
    cfg = data.load_config(make_root(tmp_path, rows))
    series = data.load_family(tmp_path, cfg)
    assert ("all", "curl") in series and series[("all", "curl")] == {}


def rewrite(root: Path, name: str, header: list[str], rows: list[list]) -> None:
    write_csv(root / "data" / name, header, rows)


@pytest.mark.parametrize(
    ("row", "message"),
    [
        (["2026-W40", "all", "no_such_family", 20, 1, 5, 1], "unknown family"),
        (["2026-W40", "everyone", "pytest", 20, 1, 5, 1], "unknown scope"),
        (["2026-40", "all", "pytest", 20, 1, 5, 1], "not an ISO week"),
        (["2026-W40", "all", "pytest", 9, 1, 5, 1], "below the floor"),
        (["2026-W40", "all", "pytest", 20, 1, "suppressed", 1], "some cells suppressed"),
        (["2026-W40", "all", "pytest", 20, 25, 5, 1], "contradict"),
        (["2026-W40", "all", "pytest", 20, 5, 30, 1], "contradict"),
        (["2026-W40", "all", "pytest", 20, 1, 5, 2], "contradict"),
        (["2026-W40", "all", "pytest", "twenty", 1, 5, 1], "whole number"),
        (["2026-W40", "all", "pytest", 20, 1, 5], "expected 7 cells"),
        (["2026-W40", "all", "dir/x/y", 20, 1, 5, 1], "characters outside"),
        (["2026-W40", "all", "pytest", "20\n", 1, 5, 1], "characters outside"),
        (["2026-W40\n", "all", "pytest", 20, 1, 5, 1], "characters outside"),
    ],
)
def test_a_broken_family_row_is_refused(tmp_path: Path, row: list, message: str) -> None:
    root = make_root(tmp_path, good_rows())
    rewrite(root, "weekly_family.csv", data.FAMILY_HEADER, [row])
    with pytest.raises(DataError, match=message):
        data.check_tree(root)


def test_duplicate_week_family_scope_is_refused(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows() + [family_row("2026-W40", "pytest", 100, 10)])
    with pytest.raises(DataError, match="duplicate"):
        data.check_tree(root)


def test_wrong_header_is_refused(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows())
    rewrite(root, "weekly_family.csv", ["week", "family"], [])
    with pytest.raises(DataError, match="header"):
        data.check_tree(root)


def test_the_old_header_with_a_signal_column_is_refused(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows())
    old = ["week", "scope", "family", "commands", "failures", "signal_exits", "sessions", "sessions_with_failure"]
    rewrite(root, "weekly_family.csv", old, [])
    with pytest.raises(DataError, match="header"):
        data.check_tree(root)


def test_missing_file_and_missing_config_are_refused(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows())
    (root / "data" / "guard_changes.csv").unlink()
    with pytest.raises(DataError, match="cannot read"):
        data.check_tree(root)
    (root / "config" / "analysis.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(DataError, match="analysis.json"):
        data.load_config(root)


def test_ledger_rows_are_checked(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows(), ledger=[["not_a_guard", "2026-W41", "changed", 12]])
    with pytest.raises(DataError, match="unknown guard"):
        data.check_tree(root)
    root = make_root(tmp_path / "b", good_rows(), ledger=[["check-pytest-interpreter", "2026-W41", "renamed", 12]])
    with pytest.raises(DataError, match="kind"):
        data.check_tree(root)


def test_error_rows_enforce_the_floor_and_the_denominator(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows(), errors=[["2026-W40", 100, 40, 70]])
    with pytest.raises(DataError, match="contradict"):  # more file-not-found than errors that are not blocks
        data.check_tree(root)
    root = make_root(tmp_path / "b", good_rows(), errors=[["2026-W40", 5, 1, 1]])
    with pytest.raises(DataError, match="floor"):
        data.check_tree(root)


def test_mix_holds_shares_not_counts(tmp_path: Path) -> None:
    root = make_root(tmp_path, good_rows())
    rewrite(root, "weekly_model_mix.csv", data.MIX_HEADER, [["2026-W40", "opus-5.5", 120]])
    with pytest.raises(DataError, match="share above 100"):
        data.check_tree(root)
    rewrite(root, "weekly_model_mix.csv", data.MIX_HEADER, [["2026-W40", "opus-5.5", 51], ["2026-W40", "sonnet-all", "suppressed"]])
    assert data.load_mix(root, data.load_config(root)) == {("2026-W40", "opus-5.5"): 51, ("2026-W40", "sonnet-all"): None}


def test_the_configuration_is_internally_consistent() -> None:
    cfg = data.load_config(REPO)
    assert cfg.min_cell == 10
    for guard in cfg.guards.values():
        assert all(f in cfg.families for f in guard["families"])
    assert cfg.fixed_through < cfg.confirmation_weeks[0]
