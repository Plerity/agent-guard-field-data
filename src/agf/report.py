"""Tables and sentences built from the analysis results. Presentation only: no statistic is computed here.

Every printed percentage goes through `rounding` (computed from integer counts, rounded half up). The sentences are
generated from the same objects as the tables, so a figure in prose cannot differ from the figure in its table.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from fractions import Fraction
import io
from pathlib import Path

from . import analysis as an
from . import crosscheck
from .data import (
    Change,
    Config,
    Obs,
    load_config,
    load_counts,
    load_errors,
    load_family,
    load_ledger,
    load_mix,
    load_models,
    load_pools,
)
from .rounding import fixed, pct, signed_pts
from .stats import wilson

BAR_WIDTH = 28


@dataclass(frozen=True)
class Results:
    cfg: Config
    family: dict
    errors: dict
    ledger: list[Change]
    steps: list[an.Step]
    flats: list[an.Flat]
    confirmations: list[an.Confirmation]
    has_confirmation: bool
    counts: dict[str, str]


def compute(root: Path) -> Results:
    cfg = load_config(root)
    family = load_family(root, cfg)
    errors = load_errors(root, cfg)
    ledger = load_ledger(root, cfg)
    pools = load_pools(root, cfg)
    steps = an.run_steps(cfg, family, errors, ledger, pools)
    flats = an.run_flat(cfg, family, ledger)
    has_conf = any(w in series for series in family.values() for w in cfg.confirmation_weeks)
    confirmations = an.run_confirmation(cfg, family, errors, steps, flats, pools) if has_conf else []
    return Results(cfg, family, errors, ledger, steps, flats, confirmations, has_conf, load_counts(root))


def label(cfg: Config, family: str) -> str:
    if family == "wrong_folder":
        return "file-not-found share of errors"
    return cfg.families[family]["label"]


def _md(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def _interval(lo, hi, places: int = 1) -> str:
    return f"[{pct(lo, places)}, {pct(hi, places)}]"


def _diff_cell(diff: Fraction, lo, hi) -> str:
    return f"{signed_pts(diff)} {_interval_signed(lo, hi)}"


def _interval_signed(lo, hi) -> str:
    return f"[{signed_pts(lo)}, {signed_pts(hi)}]"


def _pool_cell(pool: an.Pool) -> str:
    return f"{pct(pool.rate)}% ({pool.k}/{pool.n}, {pool.weeks} wk{' pooled' if pool.pooled else ''})"


# ----------------------------------------------------------------------------------------------------------
# Exhibit 1: weekly rates
# ----------------------------------------------------------------------------------------------------------
def weekly_rows(res: Results, family: str, scope: str) -> list[dict]:
    cfg = res.cfg
    series: dict[str, Obs]
    series = res.errors if family == "wrong_folder" else res.family.get((scope, family), {})
    guards = [g for g, spec in cfg.guards.items() if family in spec["families"] or (family == "wrong_folder" and spec["series"] == "errors")]
    first = cfg.errors_first_week if family == "wrong_folder" else cfg.first_week
    last = cfg.confirmation_weeks[-1] if res.has_confirmation else cfg.fixed_through
    rows = []
    for week in an.calendar(first, last):
        marks = [f"{c.guard} {c.kind}" for c in res.ledger if c.week == week and c.guard in guards]
        rows.append({"week": week, "obs": series.get(week), "marks": marks})
    return rows


def weekly_table(res: Results, family: str, scope: str = "all") -> str:
    rows = weekly_rows(res, family, scope)
    rates = [Fraction(r["obs"].k, r["obs"].n) for r in rows if r["obs"]]
    top = max(rates) if rates and max(rates) > 0 else Fraction(1)
    partial = res.cfg.raw["window"].get("partial_weeks", {})
    lines = []
    for r in rows:
        obs: Obs | None = r["obs"]
        phase = "" if r["week"] <= res.cfg.fixed_through else " (confirmation)"
        note = " partial" if r["week"] in partial else ""
        mark = ("  <- " + "; ".join(r["marks"])) if r["marks"] else ""
        if obs is None:
            lines.append(f"{r['week']}   suppressed (fewer than {res.cfg.min_cell}){note}{mark}")
            continue
        rate = Fraction(obs.k, obs.n)
        lo, hi = wilson(obs.k, obs.n)
        bar = "#" * int(rate / top * BAR_WIDTH)
        lines.append(
            f"{r['week']} {obs.k:>6}/{obs.n:<7} {pct(rate):>5}% {_interval(lo, hi):>16} {bar:<{BAR_WIDTH}}{phase}{note}{mark}"
        )
    scope_text = res.cfg.raw["scopes"][scope]
    head = f"{label(res.cfg, family)} ({scope_text}), failures / commands, Wilson 95%"
    if family == "wrong_folder":
        head = "file-not-found errors / errors that are not guard blocks, Wilson 95%"
    return head + "\n" + "\n".join(lines)


# ----------------------------------------------------------------------------------------------------------
# Exhibit 2: steps and placebo
# ----------------------------------------------------------------------------------------------------------
def steps_table(res: Results, scope: str) -> str:
    header = ["guard", "family", "change week", "before", "after", "step (after - before)", "z", "placebo rank", "largest fall at"]
    rows = []
    for s in res.steps:
        if s.scope != scope:
            continue
        name = s.guard
        fam = label(res.cfg, s.family)
        if s.status != "tested":
            rows.append([name, fam, f"{s.change_week} ({s.kind})", "-", "-", f"not testable: {s.reason}", "-", "-", "-"])
            continue
        assert s.before and s.after and s.diff is not None and s.low is not None and s.high is not None
        rows.append(
            [
                name,
                fam,
                f"{s.change_week} ({s.kind})",
                _pool_cell(s.before),
                _pool_cell(s.after),
                _diff_cell(s.diff, s.low, s.high),
                fixed(s.z, 1) if s.z is not None else "-",
                f"{s.rank} of {s.cutovers}" if s.rank is not None else "none (weekly cells suppressed)",
                f"{s.best_week} ({signed_pts(s.best_diff)})" if s.best_diff is not None else "-",
            ]
        )
    return _md(header, rows)


def session_table(res: Results, scope: str) -> str:
    header = ["guard", "family", "change week", "sessions with a failure, before", "after", "step"]
    rows = []
    for s in res.steps:
        if s.scope != scope or s.status != "tested" or s.session_diff is None:
            continue
        assert s.before and s.after and s.before.sn and s.after.sn and s.session_low is not None and s.session_high is not None
        rows.append(
            [
                s.guard,
                label(res.cfg, s.family),
                s.change_week,
                f"{pct(Fraction(s.before.sk, s.before.sn))}% ({s.before.sk}/{s.before.sn})",
                f"{pct(Fraction(s.after.sk, s.after.sn))}% ({s.after.sk}/{s.after.sn})",
                _diff_cell(s.session_diff, s.session_low, s.session_high),
            ]
        )
    return _md(header, rows)


def step_sentences(res: Results, scope: str = "all") -> list[str]:
    out = []
    for s in res.steps:
        if s.scope != scope or s.status != "tested":
            continue
        assert s.before and s.after and s.diff is not None and s.low is not None and s.high is not None
        text = (
            f"{label(res.cfg, s.family)}, change in {s.change_week}: {pct(s.before.rate)}% of {s.before.n} before, "
            f"{pct(s.after.rate)}% of {s.after.n} after, a step of {signed_pts(s.diff)} points "
            f"{_interval_signed(s.low, s.high)}; "
        )
        if s.rank is None:
            text += "the weekly cells are suppressed, so the sides are period pools and no placebo is possible."
        else:
            text += f"the real week ranks {s.rank} of {s.cutovers} cutovers."
        if s.decline_began_before and s.diff < 0:
            text += (
                f" The fall began before the change: the largest fall at any cutover is at {s.best_week} "
                f"({signed_pts(s.best_diff)} points), earlier than {s.change_week}."
            )
        out.append(text)
    return out


def placebo_table(res: Results, guard: str, family: str, scope: str, change_week: str | None = None) -> str:
    matches = [s for s in res.steps if s.guard == guard and s.family == family and s.scope == scope and s.status == "tested"]
    if matches and all(s.rank is None for s in matches):
        return "no placebo: the weekly cells of this series are suppressed, so its step uses period pools"
    if change_week:
        matches = [s for s in matches if s.change_week == change_week]
    if not matches:
        return "no tested step for that guard, family and scope"
    out = []
    for s in matches:
        rows = []
        for week, diff in s.cut_diffs:
            tag = "real change week" if week == s.change_week else ""
            rank = 1 + sum(1 for _, d in s.cut_diffs if d < diff)
            rows.append([week, signed_pts(diff), str(rank), tag])
        out.append(f"{guard} / {label(res.cfg, family)} / change {s.change_week}: real week ranks {s.rank} of {s.cutovers}\n")
        out.append(_md(["cutover week", "after - before (points)", "rank (1 = largest fall)", ""], rows))
        out.append("")
    return "\n".join(out)


# ----------------------------------------------------------------------------------------------------------
# Exhibit 3: controls
# ----------------------------------------------------------------------------------------------------------
def controls_table(res: Results, scope: str) -> str:
    header = ["family", "weeks", "pooled rate", "Wilson 95%", "weekly range", "largest step at any cutover"]
    rows = []
    for f in res.flats:
        if f.scope != scope:
            continue
        step = "-"
        if f.step_week and f.step_diff is not None:
            step = f"{signed_pts(f.step_diff)} at {f.step_week}" + (f" (z {fixed(f.step_z, 1)})" if f.step_z is not None else "")
        rows.append(
            [
                label(res.cfg, f.family),
                str(f.weeks),
                f"{pct(f.pool.rate)}% ({f.pool.k}/{f.pool.n})",
                _interval(*f.interval),
                f"{pct(f.low_rate)}% ({f.low_week[5:]}) to {pct(f.high_rate)}% ({f.high_week[5:]})",
                step,
            ]
        )
    return _md(header, rows)


# ----------------------------------------------------------------------------------------------------------
# Exhibit 4: confirmation
# ----------------------------------------------------------------------------------------------------------
def guards_table(res: Results) -> str:
    header = ["guard", "what it checks", "covers", "dated changes in the ledger (week, kind, changed code lines)"]
    rows = []
    for gid, spec in res.cfg.guards.items():
        covers = ", ".join(label(res.cfg, f) for f in spec["families"]) or "file-not-found share of errors"
        changes = "; ".join(f"{c.week} {c.kind} ({c.lines})" for c in sorted(res.ledger, key=lambda c: c.week) if c.guard == gid)
        rows.append([gid, spec["description"], covers, changes or "none"])
    return _md(header, rows)


def confirmation_table(res: Results, scope: str) -> str:
    if not res.has_confirmation:
        return "This tree holds no confirmation weeks."
    return _confirmation_rows(res, scope) + "\n\nRule, fixed in advance: " + res.cfg.raw["confirmation"]["rule"]


def _confirmation_rows(res: Results, scope: str) -> str:
    header = ["series", "guard", "change week", "before", "after", "confirmation weeks", "confirmation Wilson 95%", "verdict"]
    rows = []
    for c in res.confirmations:
        if c.scope != scope:
            continue
        rows.append(
            [
                label(res.cfg, c.family),
                c.guard or "-",
                c.change_week or "-",
                _pool_cell(c.before) if c.before else "-",
                _pool_cell(c.after) if c.after else "-",
                _pool_cell(c.window) if c.window else "-",
                _interval(*c.interval) if c.interval else "-",
                c.verdict,
            ]
        )
    return _md(header, rows)


# ----------------------------------------------------------------------------------------------------------
# Appendix: model generations
# ----------------------------------------------------------------------------------------------------------
def models_table(root: Path) -> str:
    cfg = load_config(root)
    header = ["model", "sessions", "first week", "last week", "tool calls", "turns", "output tokens", "est. list-price USD"]
    rows = []
    for rec in load_models(root, cfg):
        name = cfg.models[rec["model_group"]]
        if rec["sessions"] == "suppressed":
            rows.append([name, "suppressed", "-", "-", "-", "-", "-", "-"])
            continue

        def cell(key: str, money: bool = False) -> str:
            med = rec[f"{key}_median"]
            return f"{med} ({rec[f'{key}_p25']} to {rec[f'{key}_p75']})"

        rows.append([name, rec["sessions"], rec["first_week"], rec["last_week"], cell("tool_calls"), cell("turns"), cell("output_tokens"), cell("cost_usd")])
    return _md(header, rows)


def mix_table(root: Path) -> str:
    cfg = load_config(root)
    mix = load_mix(root, cfg)
    weeks = sorted({w for w, _ in mix})
    groups = sorted({g for _, g in mix})
    rows = []
    for w in weeks:
        row = [w]
        for g in groups:
            row.append("-" if (w, g) not in mix else ("<10 commands" if mix[(w, g)] is None else f"{mix[(w, g)]}%"))
        rows.append(row)
    return _md(["week", *groups], rows)


# ----------------------------------------------------------------------------------------------------------
# Whole report and stored results
# ----------------------------------------------------------------------------------------------------------
def full_report(root: Path, res: Results | None = None) -> str:
    res = res or compute(root)
    cfg = res.cfg
    parts = [
        f"Agent guard field data. Fixed analysis: ISO weeks {cfg.first_week} to {cfg.fixed_through}; data through {res.counts.get('data_through_day', '?')}.",
        f"Commands kept: {res.counts.get('commands_kept', '?')}.",
        "",
        "## Guards and their dated changes",
        "",
        guards_table(res),
        "",
    ]
    for scope, desc in cfg.raw["scopes"].items():
        parts += [f"## Steps at dated guard changes ({desc})", "", steps_table(res, scope), ""]
        parts += [f"### Same steps, counted in sessions rather than commands ({desc})", "", session_table(res, scope), ""]
        parts += [f"## Series with no guard change in the fixed window ({desc})", "", controls_table(res, scope), ""]
        if res.has_confirmation:
            parts += [f"## Confirmation weeks ({desc})", "", confirmation_table(res, scope), ""]
    if any(s.family == "wrong_folder" for s in res.steps):
        parts += [
            "Note: the wrong-folder rows are not commands. They count file-not-found errors out of the errors that are not "
            "guard blocks, from the weekly error file, which starts earlier than the command data.",
            "",
        ]
    parts += ["## Sentences", ""] + [f"- {s}" for s in step_sentences(res, "all")] + [""]
    if (root / "data" / "telemetry_crosscheck.csv").is_file():
        parts += ["## Cross-check against the per-call hook telemetry", "", crosscheck.crosscheck_table(root, cfg), ""]
    parts += [
        "## Appendix: per model generation (descriptive only)",
        "",
        "Sessions with at least one tool call, 2026, synthetic, heartbeat and probe rows excluded. Median (first quartile to "
        "third quartile). The work mix changed over the year, prices changed, and the cost is the logged list-price "
        "estimate, not an invoice.",
        "",
        models_table(root),
        "",
        "## Appendix: which model generation issued the commands, by week (share of commands)",
        "",
        mix_table(root),
        "",
    ]
    return "\n".join(parts)


def _csv(header: list[str], rows: list[list[str]]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def steps_csv(res: Results) -> str:
    rows = []
    for s in res.steps:
        base = [s.guard, s.family, s.scope, s.change_week, s.kind, s.status]
        if s.status != "tested":
            rows.append([*base, *[""] * 17, "", s.reason])
            continue
        assert s.before and s.after and s.diff is not None and s.low is not None and s.high is not None
        rows.append(
            [
                *base,
                str(s.before.weeks), str(s.before.k), str(s.before.n), pct(s.before.rate),
                str(s.after.weeks), str(s.after.k), str(s.after.n), pct(s.after.rate),
                signed_pts(s.diff), signed_pts(s.low), signed_pts(s.high),
                fixed(s.z, 1) if s.z is not None else "",
                str(s.rank) if s.rank is not None else "", str(s.cutovers) if s.cutovers is not None else "",
                s.best_week or "", signed_pts(s.best_diff) if s.best_diff is not None else "",
                "yes" if s.decline_began_before else "no",
                s.mode,
                "",
            ]
        )  # fmt: skip
    header = [
        "guard_id", "family", "scope", "change_week", "kind", "status",
        "before_weeks", "before_failures", "before_commands", "before_rate_pct",
        "after_weeks", "after_failures", "after_commands", "after_rate_pct",
        "step_pts", "step_low_pts", "step_high_pts", "naive_z",
        "placebo_rank", "placebo_cutovers", "largest_fall_week", "largest_fall_pts", "fall_began_before_change", "basis", "reason",
    ]  # fmt: skip
    return _csv(header, rows)


def controls_csv(res: Results) -> str:
    rows = []
    for f in res.flats:
        rows.append(
            [
                f.family, f.scope, str(f.weeks), str(f.pool.k), str(f.pool.n), pct(f.pool.rate),
                pct(f.interval[0]), pct(f.interval[1]), pct(f.low_rate), f.low_week, pct(f.high_rate), f.high_week,
                f.step_week or "", signed_pts(f.step_diff) if f.step_diff is not None else "", fixed(f.step_z, 1) if f.step_z is not None else "",
            ]
        )  # fmt: skip
    header = [
        "family", "scope", "weeks", "failures", "commands", "rate_pct", "wilson_low_pct", "wilson_high_pct",
        "lowest_week_pct", "lowest_week", "highest_week_pct", "highest_week", "largest_step_week", "largest_step_pts", "largest_step_z",
    ]  # fmt: skip
    return _csv(header, rows)


def confirmation_csv(res: Results) -> str:
    rows = []
    for c in res.confirmations:
        w = c.window
        rows.append(
            [
                c.family, c.scope, c.guard or "", c.change_week or "",
                pct(c.before.rate) if c.before else "", pct(c.after.rate) if c.after else "",
                str(w.k) if w else "", str(w.n) if w else "", pct(w.rate) if w else "",
                pct(c.interval[0]) if c.interval else "", pct(c.interval[1]) if c.interval else "", c.verdict,
            ]
        )  # fmt: skip
    header = [
        "family", "scope", "guard_id", "change_week", "before_rate_pct", "after_rate_pct",
        "confirmation_failures", "confirmation_commands", "confirmation_rate_pct",
        "confirmation_wilson_low_pct", "confirmation_wilson_high_pct", "verdict",
    ]  # fmt: skip
    return _csv(header, rows)


def weekly_rates_csv(res: Results) -> str:
    rows = []
    for scope in res.cfg.scopes:
        for family in res.cfg.families:
            for r in weekly_rows(res, family, scope):
                obs: Obs | None = r["obs"]
                if obs is None:
                    continue
                lo, hi = wilson(obs.k, obs.n)
                rows.append([r["week"], scope, family, str(obs.k), str(obs.n), pct(Fraction(obs.k, obs.n)), pct(lo), pct(hi), ";".join(r["marks"])])
    return _csv(["week", "scope", "family", "failures", "commands", "rate_pct", "wilson_low_pct", "wilson_high_pct", "guard_changes"], rows)


def readme_table(res: Results) -> str:
    """The headline tables the README prints verbatim between its results markers."""
    parts = [
        "**Steps at dated guard changes**, all sessions. Rates are failures per command; the step is after minus before in "
        "percentage points with Newcombe's 95% interval.",
        "",
        steps_table(res, "all"),
        "",
        "Same steps, Opus 5.5 sessions only:",
        "",
        steps_table(res, "opus_5_5"),
        "",
        "**Series with no guard change in the fixed window**, all sessions:",
        "",
        controls_table(res, "all"),
    ]
    if res.has_confirmation:
        weeks = f"{res.cfg.confirmation_weeks[0]} to {res.cfg.confirmation_weeks[-1]}"
        parts += ["", f"**Confirmation weeks** ({weeks}), all sessions:", "", confirmation_table(res, "all")]
    return "\n".join(parts) + "\n"


def write_results(root: Path, out_dir: Path) -> list[Path]:
    """Write the stored results. The README quotes these files."""
    res = compute(root)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "steps.csv": steps_csv(res),
        "controls.csv": controls_csv(res),
        "weekly_rates.csv": weekly_rates_csv(res),
        "REPORT.md": full_report(root, res) + "\n",
        "README_TABLE.md": readme_table(res),
    }
    if res.has_confirmation:
        files["confirmation.csv"] = confirmation_csv(res)
    written = []
    for name, text in files.items():
        path = out_dir / name
        path.write_text(text, encoding="utf-8")
        written.append(path)
    return written
