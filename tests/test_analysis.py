from fractions import Fraction

from agf import analysis as an
from agf.data import Change, Obs, load_config

from .support import REPO, WEEKS

CFG = load_config(REPO)


def series_from(rates: list[tuple[int, int]]) -> dict[str, Obs]:
    return {w: Obs(n=n, k=k, sn=max(1, n // 4), sk=k // 2) for w, (k, n) in zip(WEEKS, rates, strict=True)}


def test_calendar_is_inclusive_and_crosses_a_year() -> None:
    assert an.calendar("2026-W38", "2026-W40") == ["2026-W38", "2026-W39", "2026-W40"]
    assert an.calendar("2026-W52", "2027-W02") == ["2026-W52", "2026-W53", "2027-W01", "2027-W02"]


def test_a_clean_step_is_measured_exactly_and_the_change_week_is_dropped() -> None:
    # 20% for weeks 38 to 41, 5% for weeks 43 to 48; the change week (42) holds a value that must not count
    rates = [(200, 1000)] * 4 + [(500, 1000)] + [(50, 1000)] * 6
    step = an.evaluate_step(Change("g", "2026-W42", "changed", 20), "pytest", "all", series_from(rates), WEEKS, 2)
    assert step.status == "tested" and step.mode == "weekly"
    assert step.before.n == 4000 and step.before.k == 800
    assert step.after.n == 6000 and step.after.k == 300
    assert step.diff == Fraction(5, 100) - Fraction(20, 100)
    assert step.low < step.diff < step.high < 0


def test_placebo_ranks_the_real_week_first_for_a_sharp_step() -> None:
    rates = [(200, 1000)] * 5 + [(50, 1000)] * 6  # the fall lands on week 43; change week 43 is the first low week
    step = an.evaluate_step(Change("g", "2026-W42", "changed", 20), "pytest", "all", series_from(rates), WEEKS, 2)
    assert step.rank == 1
    assert not step.decline_began_before


def test_a_fall_that_began_early_is_flagged() -> None:
    # the fall happens at week 40 but the change is dated week 43
    rates = [(200, 1000)] * 2 + [(50, 1000)] * 9
    step = an.evaluate_step(Change("g", "2026-W43", "changed", 20), "pytest", "all", series_from(rates), WEEKS, 2)
    assert step.best_week < step.change_week
    assert step.decline_began_before
    assert step.rank > 1


def test_too_few_weeks_on_a_side_is_not_testable() -> None:
    rates = [(100, 1000)] * 11
    step = an.evaluate_step(Change("g", "2026-W39", "changed", 20), "pytest", "all", series_from(rates), WEEKS, 2)
    assert step.status == "not_testable" and "before" in step.reason
    step = an.evaluate_step(Change("g", "2026-W48", "changed", 20), "pytest", "all", series_from(rates), WEEKS, 2)
    assert step.status == "not_testable" and "after" in step.reason


def test_a_change_week_outside_the_window_is_not_testable() -> None:
    step = an.evaluate_step(Change("g", "2026-W51", "changed", 20), "pytest", "all", series_from([(1, 100)] * 11), WEEKS, 2)
    assert step.status == "not_testable" and "outside" in step.reason


def test_suppressed_weeks_fall_back_to_period_pools_without_a_placebo() -> None:
    series = {"2026-W38": Obs(12, 8, 12, 8), "2026-W39": Obs(15, 9, 15, 9)}  # later weeks all suppressed
    pools = {
        ("2026-W38", "2026-W41", "all", "git_stash"): Obs(40, 24, 40, 24),
        ("2026-W43", "2026-W48", "all", "git_stash"): Obs(30, 3, 30, 3),
    }
    step = an.evaluate_step(Change("g", "2026-W42", "changed", 20), "git_stash", "all", series, WEEKS, 2, pools)
    assert step.status == "tested" and step.mode == "pooled"
    assert step.rank is None and step.cutovers is None and step.cut_diffs == ()
    assert step.before.pooled and step.after.pooled
    assert step.diff == Fraction(3, 30) - Fraction(24, 40)


def test_a_short_side_is_not_rescued_by_a_pool() -> None:
    pools = {
        ("2026-W38", "2026-W46", "all", "pytest"): Obs(500, 100, 100, 50),
        ("2026-W48", "2026-W48", "all", "pytest"): Obs(500, 10, 100, 5),
    }
    step = an.evaluate_step(Change("g", "2026-W47", "changed", 20), "pytest", "all", {}, WEEKS, 2, pools)
    assert step.status == "not_testable"


def test_a_flat_series_reports_its_range_and_largest_step() -> None:
    rates = [(50, 1000), (60, 1000), (40, 1000)] + [(50, 1000)] * 8
    flat = an.summarise_flat("make", "all", series_from(rates), WEEKS, 2)
    assert flat.low_rate == Fraction(40, 1000) and flat.low_week == "2026-W40"
    assert flat.high_rate == Fraction(60, 1000) and flat.high_week == "2026-W39"
    assert flat.pool.n == 11000
    assert abs(flat.step_diff) < Fraction(1, 100)


def test_confirmation_holds_only_when_the_whole_interval_is_below_the_before_rate() -> None:
    rates = [(200, 1000)] * 5 + [(50, 1000)] * 6
    series = series_from(rates)
    step = an.evaluate_step(Change("g", "2026-W42", "changed", 20), "pytest", "all", series, WEEKS, 2)
    low_weeks = {w: Obs(1000, 60) for w in CFG.confirmation_weeks}
    high_weeks = {w: Obs(1000, 190) for w in CFG.confirmation_weeks}
    assert an.confirm_step(step, low_weeks, list(CFG.confirmation_weeks)).verdict == "holds"
    assert an.confirm_step(step, high_weeks, list(CFG.confirmation_weeks)).verdict == "does not hold"
    assert an.confirm_step(step, {}, list(CFG.confirmation_weeks)).verdict == "no data"


def test_confirmation_of_a_flat_series_is_range_based() -> None:
    flat = an.summarise_flat("make", "all", series_from([(50, 1000), (60, 1000)] + [(55, 1000)] * 9), WEEKS, 2)
    inside = {w: Obs(1000, 55) for w in CFG.confirmation_weeks}
    outside = {w: Obs(1000, 200) for w in CFG.confirmation_weeks}
    assert an.confirm_flat(flat, inside, list(CFG.confirmation_weeks)).verdict == "stays within range"
    assert an.confirm_flat(flat, outside, list(CFG.confirmation_weeks)).verdict == "outside range"


def test_a_guard_change_removes_its_families_from_the_controls() -> None:
    ledger = [Change("check-pytest-interpreter", "2026-W41", "changed", 14)]
    assert "pytest" in an.changed_families(CFG, ledger)
    assert "make" not in an.changed_families(CFG, ledger)
    late = [Change("check-pytest-interpreter", "2026-W51", "changed", 14)]
    assert an.changed_families(CFG, late) == set()  # a change in the confirmation window is not a fixed-window change
