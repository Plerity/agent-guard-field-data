"""Tests for the check that no suppressed command count can be recovered from the published sums."""

from itertools import product
from pathlib import Path

from agf import data, privacy
from agf.privacy import build_equations, bounds_exposed, linear_exposed, recoverable

from .support import REPO, make_root, write_csv


def cells(**counts: int) -> dict[tuple[str, str, str], int]:
    """cells(tmux=4, make=500) -> {("all", "2026-W40", "tmux"): 4, ...}"""
    return {("all", "2026-W40", family): n for family, n in counts.items()}


def exposed(cell_counts, hidden, totals=None, pools=None, hidden_pools=()):
    eqs = build_equations(cell_counts, pools or {}, totals or {}, set(hidden), set(hidden_pools))
    return linear_exposed(eqs) | bounds_exposed(eqs)


def test_one_hidden_cell_beside_a_published_total_is_recovered() -> None:
    c = cells(tmux=4, make=500, pytest=300)
    found = exposed(c, [("all", "2026-W40", "tmux")], totals={("all", "2026-W40"): 804})
    assert found == {("c", ("all", "2026-W40", "tmux"))}


def test_two_hidden_cells_with_a_published_total_are_not_recovered() -> None:
    c = cells(tmux=4, curl=7, make=500)
    hidden = [("all", "2026-W40", "tmux"), ("all", "2026-W40", "curl")]
    assert exposed(c, hidden, totals={("all", "2026-W40"): 511}) == set()


def test_two_hidden_cells_that_sum_to_two_are_pinned_by_the_floor_of_one() -> None:
    c = cells(tmux=1, curl=1, make=500)
    hidden = [("all", "2026-W40", "tmux"), ("all", "2026-W40", "curl")]
    eqs = build_equations(c, {}, {("all", "2026-W40"): 502}, set(hidden), set())
    assert linear_exposed(eqs) == set()  # rows (1, 1): not pinned by the equations alone
    assert len(bounds_exposed(eqs)) == 2  # but each count is at least 1 and their sum is 2


def test_a_hidden_total_removes_the_equation() -> None:
    c = cells(tmux=4, make=500)
    assert exposed(c, [("all", "2026-W40", "tmux")], totals={}) == set()


def test_a_pool_with_one_hidden_week_gives_it_away_and_with_two_does_not() -> None:
    weeks = ["2026-W40", "2026-W41", "2026-W42"]
    c = {("all", w, "tmux"): n for w, n in zip(weeks, [4, 12, 11], strict=True)}
    pool = {("all", "tmux", "2026-W40", "2026-W42"): 27}
    assert exposed(c, [("all", "2026-W40", "tmux")], pools=pool) == {("c", ("all", "2026-W40", "tmux"))}
    two = [("all", "2026-W40", "tmux"), ("all", "2026-W41", "tmux")]
    assert exposed(c, two, pools=pool) == set()


def test_three_pairwise_sums_fix_all_three_counts_but_a_cycle_of_four_does_not() -> None:
    x, y, z, w = (("c", ("all", "2026-W40", name)) for name in ("a", "b", "c", "d"))
    chain = [(11, {x: 1, y: 1}), (9, {x: 1, z: 1}), (12, {y: 1, z: 1})]
    assert linear_exposed(chain) == {x, y, z}  # x + y, x + z, y + z can be solved for each
    cycle = [(11, {x: 1, y: 1}), (10, {z: 1, w: 1}), (9, {x: 1, z: 1}), (12, {y: 1, w: 1})]
    assert linear_exposed(cycle) == set()  # rank 3 over four unknowns: one degree of freedom is left


def test_the_linear_criterion_agrees_with_brute_force_on_small_systems() -> None:
    """For every small system, 'exposed' means exactly 'one feasible value' among all integer assignments."""
    shapes = [
        ({"a": 3, "b": 4}, 7, {"a", "b"}),
        ({"a": 3, "b": 4, "c": 20}, 27, {"a", "b"}),
        ({"a": 3, "b": 4, "c": 20}, 27, {"a"}),
        ({"a": 1, "b": 1}, 2, {"a", "b"}),
    ]
    for counts, total, hide in shapes:
        c = {("all", "2026-W40", name): n for name, n in counts.items()}
        hidden = [("all", "2026-W40", h) for h in hide]
        found = {key[2] for _, key in exposed(c, hidden, totals={("all", "2026-W40"): total})}
        feasible = {h: set() for h in hide}
        order = sorted(hide)
        for values in product(range(1, total + 1), repeat=len(order)):
            if sum(values) == total - sum(n for name, n in counts.items() if name not in hide):
                for name, v in zip(order, values, strict=True):
                    feasible[name].add(v)
        assert found == {h for h, vals in feasible.items() if len(vals) == 1}, (counts, hide)


def test_the_shipped_files_leave_no_suppressed_command_count_recoverable() -> None:
    assert recoverable(REPO, data.load_config(REPO)) == []


def test_every_suppressed_weekly_cell_was_checked_against_a_published_total_or_a_second_hidden_cell() -> None:
    """Each week with a hidden family cell has either no published `all` row or at least two hidden cells."""
    cfg = data.load_config(REPO)
    cell_map, _pools, totals, hidden, _hp = privacy.published_structure(REPO, cfg)
    groups: dict[tuple[str, str], int] = {}
    for scope, week, _family in hidden:
        groups[(scope, week)] = groups.get((scope, week), 0) + 1
    for group, count in groups.items():
        assert group not in totals or count >= 2, f"{group}: a lone hidden cell beside a published total"
    assert cell_map and hidden


def test_agf_check_fails_on_a_tree_where_a_cell_can_be_recovered(tmp_path: Path) -> None:
    from agf import cli

    rows = [
        ["2026-W40", "all", "pytest", 300, 20, 100, 10],
        ["2026-W40", "all", "tmux", "suppressed", "suppressed", "suppressed", "suppressed"],
        ["2026-W40", "all", "all", 304, 20, 100, 10],
    ]
    root = make_root(tmp_path, rows)
    write_csv(root / "data" / "weekly_family.csv", data.FAMILY_HEADER, rows)
    assert cli.main(["check", "--root", str(root)]) == 2


def test_contradictory_sums_are_refused_at_once_not_iterated_for_ever() -> None:
    import time

    import pytest

    x, y = ("c", ("all", "2026-W40", "a")), ("c", ("all", "2026-W40", "b"))
    start = time.monotonic()
    with pytest.raises(data.DataError, match="contradict"):
        bounds_exposed([(10, {x: 1, y: 1}), (30, {x: 1, y: 1})])
    with pytest.raises(data.DataError, match="contradict"):
        bounds_exposed([(-400, {x: 1, y: 1})])  # a hidden sum below the floor of one each
    assert time.monotonic() - start < 1


def test_agf_check_exits_2_on_a_published_total_that_is_not_the_sum(tmp_path: Path) -> None:
    import time

    from agf import cli

    rows = [
        ["2026-W40", "all", "pytest", 500, 20, 100, 10],
        ["2026-W40", "all", "tmux", "suppressed", "suppressed", "suppressed", "suppressed"],
        ["2026-W40", "all", "curl", "suppressed", "suppressed", "suppressed", "suppressed"],
        ["2026-W40", "all", "all", 100, 20, 100, 10],  # smaller than its own pytest row
    ]
    root = make_root(tmp_path, rows)
    start = time.monotonic()
    assert cli.main(["check", "--root", str(root)]) == 2
    assert time.monotonic() - start < 5
