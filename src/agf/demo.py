"""The console walk-through used for a short screen recording.

`render` rebuilds the text from the data files. `agf demo --replay` prints the stored copy (`results/demo_replay.txt`)
without reading any data file; a test checks that the stored copy equals a fresh render.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import sys
import time

from . import crosscheck
from . import report as rp
from .rounding import pct, signed_pts

REPLAY_FILE = Path("results") / "demo_replay.txt"
WIDTH = 100


def _rule(title: str) -> str:
    return f"\n== {title} " + "=" * max(3, WIDTH - len(title) - 4)


def _step_line(res: rp.Results, s) -> str:
    fam = rp.label(res.cfg, s.family)
    if s.status != "tested":
        return f"  {s.guard:<30} {fam:<22} {s.change_week}  not testable: {s.reason}"
    return (
        f"  {s.guard:<30} {fam:<22} {s.change_week}  {pct(s.before.rate):>5}% -> {pct(s.after.rate):>5}%  "
        f"step {signed_pts(s.diff):>6} [{signed_pts(s.low)}, {signed_pts(s.high)}]  "
        + (f"placebo rank {s.rank} of {s.cutovers}" if s.rank is not None else "no placebo (pooled)")
        + ("  (fall began before the change)" if s.decline_began_before and s.diff < 0 else "")
    )


def render(root: Path) -> str:
    res = rp.compute(root)
    cfg = res.cfg
    out = [
        "agf: did a check that runs before an agent's shell command change what the agent did?",
        f"one developer's coding-agent usage; weekly failure rates per command family; ISO weeks {cfg.first_week} to {cfg.fixed_through} fixed,",
        f"then {cfg.confirmation_weeks[0]} to {cfg.confirmation_weeks[-1]} as a confirmation. Observational; read the limits in the README.",
        _rule("1. one family, week by week (pytest, all sessions)"),
        rp.weekly_table(res, "pytest", "all"),
        _rule("2. steps at dated guard changes (all sessions)"),
        "  failure rate before -> after, step in percentage points [95% interval], where the real week ranks among every cutover",
    ]
    out += [_step_line(res, s) for s in res.steps if s.scope == "all"]
    studied = cfg.families["pytest"]["guards"][0]  # the check the README studies; the others are listed in the steps
    pytest_step = next(
        (s for s in res.steps if s.guard == studied and s.family == "pytest" and s.scope == "all" and s.status == "tested"), None
    )
    if pytest_step is not None:
        out += [_rule("3. the placebo for the pytest step"), rp.placebo_table(res, pytest_step.guard, "pytest", "all", pytest_step.change_week)]
    out += [_rule("4. series with no guard change in the fixed window (all sessions)")]
    for f in res.flats:
        if f.scope == "all":
            out.append(
                f"  {rp.label(cfg, f.family):<28} {pct(f.pool.rate):>5}%  weekly range {pct(f.low_rate)}% to {pct(f.high_rate)}%"
                + (f"  largest step {signed_pts(f.step_diff)} at {f.step_week}" if f.step_week and f.step_diff is not None else "")
            )
    out += [_rule("5. confirmation weeks")]
    if res.has_confirmation:
        out.append("  not blind for pytest, git stash or the wrong-folder series; the rule is lenient (below the earlier before-rate)")
        for c in res.confirmations:
            if c.scope == "all" and c.window:
                out.append(
                    f"  {(c.guard or '-'):<30} {rp.label(cfg, c.family):<22} {pct(c.window.rate):>5}% of {c.window.n} commands: {c.verdict}"
                )
    else:
        out.append("  this tree holds no confirmation weeks")
    if (root / "data" / "telemetry_crosscheck.csv").is_file():
        out += [_rule("6. cross-check: most of the 2026-W50 pytest rise; part of W51 is unexplained (second record, per call)")]
        out.append("  a guard's own block counts as a failure; this separates one host-wide limit from the rest")
        tel = crosscheck.load_crosscheck(root, cfg)
        for (week, family), cell in sorted(tel.items()):
            if family == "pytest" and cell is not None:
                calls, limit, other, errors = cell
                out.append(
                    f"  {week}  {calls:>5} calls  rate {pct(Fraction(limit + other + errors, calls)):>5}%  "
                    f"without the concurrency-limit blocks {pct(Fraction(other + errors, calls - limit)):>5}%"
                )
    out.append("")
    return "\n".join(out)


def run(root: Path, replay: bool, pause: float = 0.0) -> int:
    if replay:
        path = root / REPLAY_FILE
        if not path.is_file():
            print(f"agf: no stored demo at {REPLAY_FILE}; run 'agf report --write results' first", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
    else:
        text = render(root)
    if pause <= 0:
        sys.stdout.write(text)
        return 0
    block: list[str] = []
    for line in text.splitlines(keepends=True):
        if line.startswith("\n== ") or line.startswith("== "):
            sys.stdout.write("".join(block))
            sys.stdout.flush()
            block = []
            time.sleep(pause)
        block.append(line)
    sys.stdout.write("".join(block))
    return 0


__all__ = ["REPLAY_FILE", "render", "run"]
