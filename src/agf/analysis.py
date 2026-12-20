"""The analysis, fixed before the confirmation weeks were extracted (see the README, "How the analysis was fixed").

A *series* is a mapping week -> `Obs` (n trials, k failures) over the weeks that are not suppressed.

For every guard change in the ledger that falls inside the fixed window:

* before = the series' usable weeks strictly before the change week, after = those strictly after it; the change
  week itself is dropped because the change happened somewhere inside it (guard dates are file-level);
* the step is the difference of the pooled failure proportions, after minus before, with Newcombe's 95% interval;
* the placebo computes the same step at every calendar week of the window that leaves at least `min_side_weeks`
  usable weeks on each side, and reports where the real week ranks (1 = the largest fall).

A series with no change in the window is summarised by the range of its weekly rates and the largest step any
cutover produces. The confirmation weeks are compared with the fixed result by the rule in the configuration.
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime as dt
from decimal import Decimal
from fractions import Fraction

from .data import Change, Config, Obs
from .stats import newcombe_diff, pooled_z, wilson


@dataclass(frozen=True)
class Pool:
    weeks: int
    n: int
    k: int
    sn: int | None
    sk: int | None
    pooled: bool = False  # True when `weeks` counts calendar weeks of a published period pool, not usable weekly cells

    @property
    def rate(self) -> Fraction:
        return Fraction(self.k, self.n)


@dataclass(frozen=True)
class Step:
    guard: str
    family: str  # family id, or "wrong_folder" for the errors series
    scope: str
    change_week: str
    kind: str
    lines: int
    status: str  # "tested" or "not_testable"
    reason: str
    before: Pool | None = None
    after: Pool | None = None
    diff: Fraction | None = None
    low: Decimal | None = None
    high: Decimal | None = None
    z: Decimal | None = None
    session_diff: Fraction | None = None
    session_low: Decimal | None = None
    session_high: Decimal | None = None
    rank: int | None = None
    cutovers: int | None = None
    best_week: str | None = None
    best_diff: Fraction | None = None
    cut_diffs: tuple[tuple[str, Fraction], ...] = ()
    mode: str = "weekly"  # "weekly" (usable weekly cells; has a placebo) or "pooled" (period pools; no placebo)

    @property
    def decline_began_before(self) -> bool:
        """True when some earlier cutover shows a strictly larger fall than the real change week does."""
        return (
            self.status == "tested"
            and self.best_week is not None
            and self.best_week < self.change_week
            and self.best_diff is not None
            and self.diff is not None
            and self.best_diff < self.diff
        )


@dataclass(frozen=True)
class Flat:
    family: str
    scope: str
    weeks: int
    pool: Pool
    low_rate: Fraction
    low_week: str
    high_rate: Fraction
    high_week: str
    interval: tuple[Decimal, Decimal]
    step_week: str | None
    step_diff: Fraction | None
    step_z: Decimal | None
    cutovers: int


@dataclass(frozen=True)
class Confirmation:
    family: str
    scope: str
    guard: str | None
    change_week: str | None
    before: Pool | None
    after: Pool | None
    window: Pool | None
    interval: tuple[Decimal, Decimal] | None
    verdict: str
    detail: str


def week_monday(week: str) -> dt.date:
    year, number = week.split("-W")
    return dt.date.fromisocalendar(int(year), int(number), 1)


def calendar(first: str, last: str) -> list[str]:
    day, end, out = week_monday(first), week_monday(last), []
    while day <= end:
        y, w, _ = day.isocalendar()
        out.append(f"{y}-W{w:02d}")
        day += dt.timedelta(days=7)
    return out


def pool(series: dict[str, Obs], weeks: list[str]) -> Pool | None:
    got = [series[w] for w in weeks if w in series]
    if not got:
        return None
    with_sessions = all(o.sn is not None and o.sk is not None for o in got)
    return Pool(
        weeks=len(got),
        n=sum(o.n for o in got),
        k=sum(o.k for o in got),
        sn=sum(o.sn for o in got if o.sn is not None) if with_sessions else None,
        sk=sum(o.sk for o in got if o.sk is not None) if with_sessions else None,
    )


def _sides(series: dict[str, Obs], cut: str, weeks: list[str], min_side: int) -> tuple[Pool, Pool] | None:
    before = pool(series, [w for w in weeks if w < cut])
    after = pool(series, [w for w in weeks if w > cut])
    if before is None or after is None or before.weeks < min_side or after.weeks < min_side:
        return None
    return before, after


def cutover_diffs(series: dict[str, Obs], weeks: list[str], min_side: int) -> list[tuple[str, Fraction]]:
    """After-minus-before pooled difference at every calendar week that leaves enough usable weeks on both sides."""
    out = []
    for cut in weeks:
        sides = _sides(series, cut, weeks, min_side)
        if sides is not None:
            out.append((cut, sides[1].rate - sides[0].rate))
    return out


def _pool_of(obs: Obs, weeks: int) -> Pool:
    return Pool(weeks=weeks, n=obs.n, k=obs.k, sn=obs.sn, sk=obs.sk, pooled=True)


def _pooled_sides(
    pools: dict, change_week: str, weeks: list[str], scope: str, family: str, min_side: int
) -> tuple[Pool, Pool] | None:
    """The two period pools around a change, used when weekly cells are suppressed. No placebo is possible on them.

    Each side must still span at least `min_side` calendar weeks: a pool does not rescue a side that is simply short.
    """
    first, last = weeks[0], weeks[-1]
    if not first < change_week < last:
        return None
    lo_before, hi_before = first, calendar(first, change_week)[-2]
    lo_after, hi_after = calendar(change_week, last)[1], last
    if len(calendar(lo_before, hi_before)) < min_side or len(calendar(lo_after, hi_after)) < min_side:
        return None
    before = pools.get((lo_before, hi_before, scope, family))
    after = pools.get((lo_after, hi_after, scope, family))
    if before is None or after is None:
        return None
    return _pool_of(before, len(calendar(lo_before, hi_before))), _pool_of(after, len(calendar(lo_after, hi_after)))


def evaluate_step(
    change: Change, family: str, scope: str, series: dict[str, Obs], weeks: list[str], min_side: int, pools: dict | None = None
) -> Step:
    base = {"guard": change.guard, "family": family, "scope": scope, "change_week": change.week, "kind": change.kind, "lines": change.lines}
    if change.week not in weeks:
        return Step(**base, status="not_testable", reason="the change week is outside the fixed window")
    sides = _sides(series, change.week, weeks, min_side)
    mode = "weekly"
    if sides is None and pools:
        sides = _pooled_sides(pools, change.week, weeks, scope, family, min_side)
        mode = "pooled"
    if sides is None:
        before = pool(series, [w for w in weeks if w < change.week])
        after = pool(series, [w for w in weeks if w > change.week])
        side = "before" if before is None or before.weeks < min_side else "after"
        short = len([w for w in weeks if (w < change.week if side == "before" else w > change.week)]) < min_side
        why = f"the window leaves fewer than {min_side} weeks on that side" if short else "weekly cells are suppressed and so is the pooled cell"
        return Step(**base, status="not_testable", reason=f"too little data {side} the change: {why}")
    before, after = sides
    diff, low, high = newcombe_diff(after.k, after.n, before.k, before.n)
    session_fields: dict = {}
    if before.sn and after.sn and before.sk is not None and after.sk is not None:
        sd, sl, sh = newcombe_diff(after.sk, after.sn, before.sk, before.sn)
        session_fields = {"session_diff": sd, "session_low": sl, "session_high": sh}
    placebo: dict = {}
    if mode == "weekly":
        cuts = cutover_diffs(series, weeks, min_side)
        best_week, best_diff = min(cuts, key=lambda c: (c[1], c[0]))
        placebo = {
            "rank": 1 + sum(1 for _, d in cuts if d < diff),
            "cutovers": len(cuts),
            "best_week": best_week,
            "best_diff": best_diff,
            "cut_diffs": tuple(cuts),
        }
    return Step(
        **base,
        status="tested",
        reason="",
        before=before,
        after=after,
        diff=diff,
        low=low,
        high=high,
        z=pooled_z(after.k, after.n, before.k, before.n),
        mode=mode,
        **placebo,
        **session_fields,
    )




def summarise_flat(family: str, scope: str, series: dict[str, Obs], weeks: list[str], min_side: int) -> Flat | None:
    usable = [w for w in weeks if w in series]
    whole = pool(series, usable)
    if whole is None:
        return None
    rates = {w: Fraction(series[w].k, series[w].n) for w in usable}
    low_week = min(usable, key=lambda w: (rates[w], w))
    high_week = max(usable, key=lambda w: (rates[w], w))
    cuts = cutover_diffs(series, weeks, min_side)
    step_week = step_diff = step_z = None
    if cuts:
        step_week, step_diff = max(cuts, key=lambda c: (abs(c[1]), c[0]))
        sides = _sides(series, step_week, weeks, min_side)
        if sides is not None:
            step_z = pooled_z(sides[1].k, sides[1].n, sides[0].k, sides[0].n)
    return Flat(
        family, scope, len(usable), whole, rates[low_week], low_week, rates[high_week], high_week,
        wilson(whole.k, whole.n), step_week, step_diff, step_z, len(cuts),
    )  # fmt: skip


def confirmation_pool(series: dict[str, Obs], conf_weeks: list[str], pools: dict, scope: str, family: str, pooled: bool) -> Pool | None:
    """The confirmation weeks pooled: from usable weekly cells, or (for a pooled step) from the published period pool."""
    if pooled:
        got = pools.get((conf_weeks[0], conf_weeks[-1], scope, family))
        return _pool_of(got, len(conf_weeks)) if got is not None else None
    return pool(series, conf_weeks)


def confirm_step(step: Step, series: dict[str, Obs], conf_weeks: list[str], pools: dict | None = None) -> Confirmation:
    window = confirmation_pool(series, conf_weeks, pools or {}, step.scope, step.family, step.mode == "pooled")
    if window is None:
        return Confirmation(step.family, step.scope, step.guard, step.change_week, step.before, step.after, None, None, "no data", "no usable confirmation week")
    interval = wilson(window.k, window.n)
    before_rate = step.before.rate  # type: ignore[union-attr]
    exact_upper = Fraction(interval[1])
    holds = exact_upper < before_rate
    return Confirmation(
        step.family, step.scope, step.guard, step.change_week, step.before, step.after, window, interval,
        "holds" if holds else "does not hold",
        "upper end of the confirmation interval is below the before rate" if holds else "the confirmation interval reaches the before rate",
    )  # fmt: skip


def confirm_flat(flat: Flat, series: dict[str, Obs], conf_weeks: list[str], pools: dict | None = None) -> Confirmation:
    window = pool(series, conf_weeks) or confirmation_pool(series, conf_weeks, pools or {}, flat.scope, flat.family, True)
    if window is None:
        return Confirmation(flat.family, flat.scope, None, None, None, None, None, None, "no data", "no usable confirmation week")
    inside = flat.low_rate <= window.rate <= flat.high_rate
    return Confirmation(
        flat.family, flat.scope, None, None, None, None, window, wilson(window.k, window.n),
        "stays within range" if inside else "outside range",
        "the confirmation rate lies inside the weekly range of the fixed window" if inside else "the confirmation rate lies outside the weekly range of the fixed window",
    )  # fmt: skip


def series_for(cfg: Config, family_data: dict, errors: dict[str, Obs], guard: str, family: str, scope: str) -> dict[str, Obs]:
    if cfg.guards[guard]["series"] == "errors":
        return errors
    return family_data.get((scope, family), {})


def guard_targets(cfg: Config, guard: str) -> list[tuple[str, str]]:
    """(family id, scope) pairs a guard's changes are tested on."""
    if cfg.guards[guard]["series"] == "errors":
        return [("wrong_folder", "all")]
    return [(fam, scope) for fam in cfg.guards[guard]["families"] for scope in cfg.scopes]


def fixed_window(cfg: Config, series_kind: str) -> list[str]:
    first = cfg.errors_first_week if series_kind == "errors" else cfg.first_week
    return calendar(first, cfg.fixed_through)


def run_steps(cfg: Config, family_data: dict, errors: dict[str, Obs], ledger: list[Change], pools: dict | None = None) -> list[Step]:
    steps = []
    for change in sorted(ledger, key=lambda c: (c.week, c.guard)):
        if change.week > cfg.fixed_through:
            continue
        kind = cfg.guards[change.guard]["series"]
        weeks = fixed_window(cfg, kind)
        for family, scope in guard_targets(cfg, change.guard):
            series = series_for(cfg, family_data, errors, change.guard, family, scope)
            steps.append(evaluate_step(change, family, scope, series, weeks, cfg.min_side_weeks, pools))
    return steps


def changed_families(cfg: Config, ledger: list[Change]) -> set[str]:
    """Family ids whose guard changed inside the fixed window."""
    out: set[str] = set()
    for change in ledger:
        if change.week <= cfg.fixed_through:
            out.update(cfg.guards[change.guard]["families"])
            if cfg.guards[change.guard]["series"] == "errors":
                out.add("wrong_folder")
    return out


def run_flat(cfg: Config, family_data: dict, ledger: list[Change]) -> list[Flat]:
    """Series with no guard change in the fixed window: the negative controls."""
    skip = changed_families(cfg, ledger)
    weeks = fixed_window(cfg, "family")
    out = []
    for scope in cfg.scopes:
        for family in cfg.families:
            if family in skip or family == "all":
                continue
            flat = summarise_flat(family, scope, family_data.get((scope, family), {}), weeks, cfg.min_side_weeks)
            if flat is not None:
                out.append(flat)
    return out


def run_confirmation(
    cfg: Config, family_data: dict, errors: dict[str, Obs], steps: list[Step], flats: list[Flat], pools: dict | None = None
) -> list[Confirmation]:
    conf = list(cfg.confirmation_weeks)
    out = []
    for step in steps:
        if step.status == "tested":
            out.append(confirm_step(step, series_for(cfg, family_data, errors, step.guard, step.family, step.scope), conf, pools))
    for flat in flats:
        out.append(confirm_flat(flat, family_data.get((flat.scope, flat.family), {}), conf, pools))
    return out
