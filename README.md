# agent-guard-field-data

- **What it is for:** Looking at whether dated changes to the checks that run before a coding agent's commands were followed by changes in its failure rates, against dates with no change and command families no change touched. It cannot show cause.
- **Who would use it:** People who build guards or hooks for coding agents and want to see how failure rates moved around a change, and what a before-and-after comparison cannot tell them.
- **Headline result:** The pytest failure rate (commands the agent harness marked as errors, a guard's own blocks included, as a share of pytest commands) fell by more than half, from 15.1% in the three weeks before the interpreter check's change to 7.3% in the seven weeks after, but the fall cannot be credited to that check: it began before the change. Observational, one developer, one codebase.

Weekly failure rates of one developer's coding-agent shell commands, per command family, before and after dated
changes to the checks ("guards") that run before a command, set beside placebo cutovers, series no guard touched,
and a confirmation window. The repository holds derived aggregates only (no command text, path or identifier) and the
small Python program, `agf`, that turns them into every table below. Python 3.11+, standard library only.

**Observational, one developer, one codebase.** Nothing here shows that a guard change caused a change in failures. The
main finding is a negative one: pytest failures fell by more than half, but the fall cannot be attributed to the check
under study. It began before that check's change, and its two largest steps coincide with two other checks on test runs
that changed in the same five weeks.

## Results

Run date 2026-12-18. The analysis was fixed on data through 2026-11-29 (ISO weeks 2026-W38 to 2026-W48, per-command
records begin 2026-09-19) and its numeric results written to `results/fixed_window/`; the confirmation weeks 2026-W49 to 2026-W51
(2026-11-30 to 2026-12-18) were extracted afterwards and are reported as a confirmation, not as part of the fixed
analysis. The commands were issued by Claude Code sessions on several Claude model generations (Opus 4.8, Opus 5 and
5.5, Sonnet 5 and 5.5, Haiku 4.5 and 5.5, Fable 5 to 5.2, grouped as in `data/weekly_model_mix.csv`); this repository
calls no model. Every figure is computed from integer counts and rounded half up (see "How the analysis is scored").

<!-- results:begin -->
**Steps at dated guard changes**, all sessions. Rates are failures per command; the step is after minus before in percentage points with Newcombe's 95% interval.

| guard | family | change week | before | after | step (after - before) | z | placebo rank | largest fall at |
|---|---|---|---|---|---|---|---|---|
| check-git-stash | git stash (any form) | 2026-W39 (changed) | - | - | not testable: too little data before the change: the window leaves fewer than 2 weeks on that side | - | - | - |
| check-bare-interpreter | pytest | 2026-W40 (added) | 18.4% (953/5173, 2 wk) | 8.6% (1678/19457, 8 wk) | -9.8 [-10.9, -8.7] | -20.3 | 1 of 7 | 2026-W40 (-9.8) |
| check-bare-interpreter | pytest | 2026-W41 (changed) | 15.1% (1762/11652, 3 wk) | 7.3% (1025/13979, 7 wk) | -7.8 [-8.6, -7.0] | -19.9 | 7 of 7 | 2026-W40 (-9.8) |
| check-pytest-interpreter | pytest | 2026-W41 (changed) | 15.1% (1762/11652, 3 wk) | 7.3% (1025/13979, 7 wk) | -7.8 [-8.6, -7.0] | -19.9 | 7 of 7 | 2026-W40 (-9.8) |
| check-terminal-server-kill | tmux | 2026-W42 (added) | 11.1% (3/27, 4 wk pooled) | 3.7% (1/27, 6 wk pooled) | -7.4 [-24.6, +8.9] | -1.0 | none (weekly cells suppressed) | - |
| check-working-folder | file-not-found share of errors | 2026-W42 (added) | 9.0% (4107/45425, 16 wk) | 9.4% (1327/14122, 6 wk) | +0.4 [-0.2, +0.9] | 1.3 | 18 of 19 | 2026-W28 (-2.3) |
| check-git-stash | git stash (any form) | 2026-W44 (changed) | 64.4% (67/104, 6 wk pooled) | 22.7% (5/22, 4 wk pooled) | -41.7 [-56.9, -18.9] | -3.6 | none (weekly cells suppressed) | - |
| check-pytest-live-credentials | pytest | 2026-W44 (added) | 13.4% (3112/23190, 6 wk) | 3.7% (209/5621, 4 wk) | -9.7 [-10.3, -9.0] | -20.4 | 2 of 7 | 2026-W40 (-9.8) |
| check-pytest-interpreter | pytest | 2026-W47 (changed) | - | - | not testable: too little data after the change: the window leaves fewer than 2 weeks on that side | - | - | - |
| check-working-folder | file-not-found share of errors | 2026-W48 (changed) | - | - | not testable: too little data after the change: the window leaves fewer than 2 weeks on that side | - | - | - |

Same steps, Opus 5.5 sessions only:

| guard | family | change week | before | after | step (after - before) | z | placebo rank | largest fall at |
|---|---|---|---|---|---|---|---|---|
| check-git-stash | git stash (any form) | 2026-W39 (changed) | - | - | not testable: too little data before the change: the window leaves fewer than 2 weeks on that side | - | - | - |
| check-bare-interpreter | pytest | 2026-W40 (added) | 22.5% (371/1648, 2 wk pooled) | 9.5% (753/7902, 8 wk pooled) | -13.0 [-15.2, -10.9] | -14.9 | none (weekly cells suppressed) | - |
| check-bare-interpreter | pytest | 2026-W41 (changed) | 17.5% (694/3959, 2 wk) | 8.3% (515/6238, 7 wk) | -9.3 [-10.7, -7.9] | -14.1 | 5 of 6 | 2026-W44 (-10.8) |
| check-pytest-interpreter | pytest | 2026-W41 (changed) | 17.5% (694/3959, 2 wk) | 8.3% (515/6238, 7 wk) | -9.3 [-10.7, -7.9] | -14.1 | 5 of 6 | 2026-W44 (-10.8) |
| check-terminal-server-kill | tmux | 2026-W42 (added) | 13.0% (3/23, 4 wk pooled) | 4.3% (1/23, 6 wk pooled) | -8.7 [-28.1, +10.0] | -1.0 | none (weekly cells suppressed) | - |
| check-git-stash | git stash (any form) | 2026-W44 (changed) | 7.7% (2/26, 6 wk pooled) | 29.4% (5/17, 4 wk pooled) | +21.7 [-1.3, +46.1] | 1.9 | none (weekly cells suppressed) | - |
| check-pytest-live-credentials | pytest | 2026-W44 (added) | 15.2% (1288/8495, 5 wk) | 4.3% (94/2161, 4 wk) | -10.8 [-11.9, -9.6] | -13.4 | 1 of 6 | 2026-W44 (-10.8) |
| check-pytest-interpreter | pytest | 2026-W47 (changed) | - | - | not testable: too little data after the change: the window leaves fewer than 2 weeks on that side | - | - | - |

**Series with no guard change in the fixed window**, all sessions:

| family | weeks | pooled rate | Wilson 95% | weekly range | largest step at any cutover |
|---|---|---|---|---|---|
| python -c | 11 | 5.3% (1287/24114) | [5.1, 5.6] | 3.1% (W48) to 8.6% (W45) | -1.7 at 2026-W46 (z -2.5) |
| python from stdin | 11 | 3.7% (911/24463) | [3.5, 4.0] | 1.8% (W47) to 8.2% (W39) | -4.8 at 2026-W40 (z -9.2) |
| pkill / pgrep | 10 | 52.2% (556/1065) | [49.2, 55.2] | 16.7% (W44) to 73.0% (W41) | -25.3 at 2026-W42 (z -7.2) |
| build tool (make) | 11 | 1.3% (786/61901) | [1.2, 1.4] | 1.0% (W48) to 2.2% (W38) | -0.5 at 2026-W40 (z -3.0) |
| npm / npx / pnpm / yarn | 11 | 1.8% (609/32943) | [1.7, 2.0] | 1.1% (W43) to 3.7% (W47) | +2.0 at 2026-W46 (z 9.3) |
| curl (partly guarded) | 11 | 3.9% (259/6714) | [3.4, 4.3] | 0.0% (W38) to 5.3% (W47) | +0.9 at 2026-W46 (z 1.1) |
| psql | 11 | 4.7% (2516/53973) | [4.5, 4.8] | 3.3% (W46) to 7.0% (W38) | -2.1 at 2026-W41 (z -10.6) |
| everything else | 11 | 4.8% (25984/538994) | [4.8, 4.9] | 3.4% (W47) to 6.5% (W38) | -2.4 at 2026-W42 (z -38.0) |

**Confirmation weeks** (2026-W49 to 2026-W51), all sessions:

| series | guard | change week | before | after | confirmation weeks | confirmation Wilson 95% | verdict |
|---|---|---|---|---|---|---|---|
| pytest | check-bare-interpreter | 2026-W40 | 18.4% (953/5173, 2 wk) | 8.6% (1678/19457, 8 wk) | 9.2% (403/4385, 3 wk) | [8.4, 10.1] | holds |
| pytest | check-bare-interpreter | 2026-W41 | 15.1% (1762/11652, 3 wk) | 7.3% (1025/13979, 7 wk) | 9.2% (403/4385, 3 wk) | [8.4, 10.1] | holds |
| pytest | check-pytest-interpreter | 2026-W41 | 15.1% (1762/11652, 3 wk) | 7.3% (1025/13979, 7 wk) | 9.2% (403/4385, 3 wk) | [8.4, 10.1] | holds |
| tmux | check-terminal-server-kill | 2026-W42 | 11.1% (3/27, 4 wk pooled) | 3.7% (1/27, 6 wk pooled) | 5.6% (1/18, 3 wk pooled) | [1.0, 25.8] | does not hold |
| file-not-found share of errors | check-working-folder | 2026-W42 | 9.0% (4107/45425, 16 wk) | 9.4% (1327/14122, 6 wk) | 11.0% (1006/9146, 3 wk) | [10.4, 11.7] | does not hold |
| git stash (any form) | check-git-stash | 2026-W44 | 64.4% (67/104, 6 wk pooled) | 22.7% (5/22, 4 wk pooled) | 16.7% (3/18, 3 wk pooled) | [5.8, 39.2] | holds |
| pytest | check-pytest-live-credentials | 2026-W44 | 13.4% (3112/23190, 6 wk) | 3.7% (209/5621, 4 wk) | 9.2% (403/4385, 3 wk) | [8.4, 10.1] | holds |
| python -c | - | - | - | - | 4.8% (95/1981, 3 wk) | [3.9, 5.8] | stays within range |
| python from stdin | - | - | - | - | 4.1% (195/4715, 3 wk) | [3.6, 4.7] | stays within range |
| pkill / pgrep | - | - | - | - | 47.0% (109/232, 3 wk) | [40.7, 53.4] | stays within range |
| build tool (make) | - | - | - | - | 1.0% (165/17196, 3 wk) | [0.8, 1.1] | outside range |
| npm / npx / pnpm / yarn | - | - | - | - | 2.8% (122/4299, 3 wk) | [2.4, 3.4] | stays within range |
| curl (partly guarded) | - | - | - | - | 4.5% (46/1019, 3 wk) | [3.4, 6.0] | stays within range |
| psql | - | - | - | - | 3.6% (275/7656, 3 wk) | [3.2, 4.0] | stays within range |
| everything else | - | - | - | - | 3.9% (3701/95390, 3 wk) | [3.8, 4.0] | stays within range |

Rule, fixed in advance: A step 'holds' when the upper end of the confirmation weeks' Wilson 95% interval is below the pooled before rate. A family with no step 'stays within range' when the confirmation rate lies inside the range of its weekly rates in the fixed window.
<!-- results:end -->

Read the table with these limits; each one changes what a number can mean.

- **The model changed during the window.** Half of the commands in 2026-W38 came from Opus 4.8; from 2026-W39 on Opus 5.5
  issued between 39% and 67% of them and Sonnet sessions most of the rest (`agf report --mix`). The "Opus 5.5 only"
  rows keep the main session's model fixed; sub-agents inside those sessions run other models, and the rows are not a
  randomised comparison either.
- **An error is not a mistake.** A "failure" is a command the agent harness marked as an error, other than one stopped by a
  signal (exit 130, 137 or 143) where an exit code was recorded; it was recorded for about a third of failures, so the
  rest stay in. It includes failing tests, ordinary non-zero exits (`pgrep` exits 1 when nothing matches), and a command
  a guard refused to run: **a guard's own block counts as a failure**, so tightening a guard can raise the rate it was
  meant to lower (see 7 below).
- **Error definitions changed** over the year in the system that records them, and the per-command records only begin on
  2026-09-19. The series cannot be extended backwards.
- **Guard dates are file-level**: the week a guard's source file changed by a material amount, not the week the agent
  first met the new behaviour. Two changes in one week are indistinguishable.
- **Commands are not independent.** The intervals treat each command (or session) as an independent trial; commands in one
  session are correlated, so the intervals are narrower than the data deserve. The placebo rank does not rely on that.
- **The comparison series are not all untouched.** The second record shows that curl calls are blocked by checks on
  outbound fetches every week (a few in a hundred calls), so curl is only partly a control; npm calls are blocked by
  checks other than the concurrency limit at about 2 in 100 calls and the build tool at a smaller share (the column
  "blocked by other checks" of the cross-check table). A check on bare interpreter names, added in 2026-W40, also
  reaches `python -c` and python-from-standard-input runs, so those two controls were touched in W40 and W41. The cleanest
  control metric is the error rate among calls no check blocked; the last column of the cross-check table gives it
  from 2026-W47 on (`agf report --crosscheck`).
- **Two sources.** Every figure above and in "What the numbers support" comes from the session index (2026-09-19 to
  2026-12-18) except the cross-check table and the sentences that cite "the second record", which come from a separate per-call
  record that starts on 2026-11-17 and separates blocked from errored calls.
- **Cells under 10 are suppressed**, not zero. A "not testable" step is missing data, not a null result. Where a
  published total would let a suppressed cell be recovered by subtraction (through a week's `all` row or a period pool),
  the total or a neighbouring cell is suppressed too, so a suppressed cell is not always a small one; `agf check`
  verifies that no suppressed command count can be recovered from the weekly `all` rows and the period pools. Failure counts of suppressed cells
  are not protected the same way: a published total of zero failures says that every cell inside it had none.
- **The latest days are incomplete in the session index** (sessions still open are indexed when they end); the cross-check
  below shows 2026-W51 about a quarter short of the second record.

### What the numbers support

1. **pytest: a large fall, and three checks on test runs that changed within five weeks.** Failures per
   command fell from 15.1% in the three weeks before the 2026-W41 change of the interpreter check (the check under study) to
   7.3% in the seven weeks after (step -7.8 points [-8.6, -7.0]); 47.7% of sessions that ran pytest had a failed run before and
   15.9% after (session-weeks). The weekly rates were 18.4% (W39), 12.5% (W40), 11.9% (W41), 12.4% (W42), 10.3% (W43) and
   5.2% (W44): the fall was already under way at the W41 change. The real W41 week ranks 7 of 7 among the cutovers (1 = the
   largest fall). The two largest steps are at W40 (-9.8 points, rank 1 of 7), the week a check on bare interpreter names was
   added, and W44 (-9.7 points [-10.3, -9.0], rank 2 of 7), the week a check on starting test runs with live credentials
   was added. In Opus 5.5 sessions alone the interpreter check's W41 step ranks 5 of 6, and the largest step is again at W44
   (-10.8 points, 15.2% to 4.3%). So the falls line up with two other checks, not with the one under study; they also line up
   with the model mix and the work, which moved in the same weeks, and the data cannot separate any of these. They neither
   show nor exclude an effect of each check. The interpreter check was already live before the window began, so its W41
   change is a later change to a running check, not an introduction.
2. **A guard with no visible effect: the wrong-folder check.** The share of errors (not counting guard blocks) that were
   file-not-found went from 9.0% to 9.4% across the change (+0.4 points [-0.2, +0.9]); the real week ranks 18 of 19 and the
   largest fall at any cutover is at 2026-W28, before the guard existed. File-not-found errors are only a proxy for the
   problem this check is aimed at, which the records do not capture, so a null here does not mean the check does nothing.
3. **git stash: a fall in the pooled counts that the weekly cells place earlier and a single model does not show.**
   Any-form `git stash` commands failed 64.4% (67 of 104) before the 2026-W44 change and 22.7% (5 of 22) after, a step of
   -41.7 points [-56.9, -18.9]. Most weekly cells are suppressed (fewer than 10 stash commands), so these sides are period
   pools and no placebo is possible. The weekly cells that exist are 61.9% (W39), 72.7% (W40) and 82.4% (W41): stash use had
   mostly disappeared by W42, before the W44 change. In Opus 5.5 sessions alone the step is the other way (7.7% of 26
   before, 29.4% of 17 after, +21.7 points [-1.3, +46.1], an interval that includes zero), so a fall across all sessions can
   come from which model was issuing the commands. The check had been live since before the window.
4. **tmux: nothing can be said.** 27 commands before and 27 after (11.1% to 3.7%, step -7.4 points [-24.6, +8.9]); the
   interval spans zero. The guard stops one subcommand and the family is every tmux command.
5. **Series no guard touched are mostly steady, not all flat.** Inline `python -c` failed 5.3% overall, 3.1% to 8.6% by
   week, with a largest step of -1.7 points; the build tool (make) 1.3%, 1.0% to 2.2%. But python from standard input
   fell 4.8 points at one cutover, psql 2.1, everything else 2.4, and npm rose 2.0. Ordinary families move by up to
   about five points between cutovers in this data: that is the yardstick for reading the pytest step, which is larger
   than every one of them except the pkill/pgrep series, which is volatile (16.7% to 73.0% by week) because `pgrep`
   exits 1 when nothing matches. The python `-c` and python-from-standard-input rows are not clean controls for W40 and
   W41, when the bare-interpreter check was added (see the limits above).
6. **Confirmation, 2026-11-30 to 12-18 (not blind for pytest, stash or the wrong-folder series; see "How the analysis was
   fixed").** By the rule fixed in advance (shown under the confirmation table), the pytest and stash steps "hold" and the
   wrong-folder and tmux steps "do not hold" (the tmux interval is too wide to mean anything, the wrong-folder share rose to
   11.0%). The rule is lenient: pytest "holds" at 9.2% [8.4, 10.1], which is below the earlier before-rates but above the
   after rates and well above 3.9% in 2026-W49. The cross-check (second record, from 2026-11-17) explains most of the 2026-W50 rise:
   in 2026-W50, 192 of 2,214 pytest calls were blocked by a host-wide limit on concurrent heavy commands, a different check
   from the ones under study, and without those blocks the rate was 1.9%. In 2026-W51 the rate without them is 5.3% (14.9%
   with them): 82 calls were blocked by other checks, against 22 in W50, and that column includes the interpreter check
   under study, which changed in W50. The W51 residual is not explained here. The pooled window also hides a change inside
   it: python `-c` failed 3.0% in 2026-W50 and 11.0% in 2026-W51 in the session index; the second record shows why, 84 of 878
   `-c` calls blocked by other checks in W51 (the check on inline Python changed that week) against 16 of 1,037 in W50, and
   only 2.9% of the calls no check blocked ending in an error. The pooled confirmation rate for `-c` (4.8%) "stays within
   range" only because the pool averages the weeks.
7. **A guard that blocks raises the failure rate it counts.** The two December examples above (the concurrency limit on
   pytest, the changed inline-Python check) are blocks counted as failures. Reading a rise in this series as "the agent
   got worse" would be wrong for both; reading a fall as "the agent learned" is wrong in the same way when the guard
   simply stopped the command from being tried.

## What this is

A field study of one developer's coding-agent usage from 2026-09-19 to 2026-12-18: the weekly failure rate of shell commands
per command family, with the dates of changes to the checks that run before those commands, so that a guard change can be
read against a placebo and against families it does not touch. It is the production companion to a synthetic study of
written instructions against pre-edit checks (`agent-instructions-ablation`). The raw session records are not published;
this repository holds only the aggregates and the code that reads them.

## Quick start

```bash
git clone https://github.com/plerity/agent-guard-field-data
cd agent-guard-field-data
python -m venv .venv && . .venv/bin/activate
pip install -e '.[test]'

agf check                      # validate every data file and the configuration
agf report                     # the tables above, from the data files
agf report --weekly pytest     # week by week, with Wilson intervals and the guard-change weeks marked
agf placebo --guard check-pytest-interpreter --family pytest --week 2026-W41
agf demo --replay              # a short walk-through, printed from the stored copy
python -m pytest tests/
```

Everything is offline and deterministic: the inputs are the CSV files in `data/`, and there is no live mode to run. The
extraction from the raw session records happened on the author's machine and its code is not included (it reads
commands, which this repository must not contain). `agf report --write results` rewrites the files in `results/`;
a test fails if they are stale. `agf --help` lists the options (`--scope opus_5_5`, `--models`, `--mix`, `--crosscheck`).
File formats are in [`DATA.md`](DATA.md).

## How the analysis is scored

- **Unit and failure.** One agent-issued shell command; a failure is as defined under the table.
- **Families.** A fixed list (`config/analysis.json`): `git_stash`, `pytest`, `python_c`, `python_stdin`, `pkill_pgrep`, `tmux`,
  `make`, `npm`, `curl`, `psql`, `other`, and `all`. The rules that map a command to a family are in `DATA.md`.
- **Weeks and cells.** ISO weeks in UTC. A cell with fewer than 10 commands is `suppressed`.
- **Step at a guard change.** Before = the usable weeks strictly before the change week; after = those strictly after; the
  change week is dropped. The step is the difference of the pooled failure proportions (after minus before) with Newcombe's
  hybrid score 95% interval, and a pooled z that treats commands as independent. At least two weeks are needed on each
  side. When weekly cells are suppressed the sides are the published period pools instead (`period_pools.csv`) and there
  is no placebo.
- **Placebo.** The same step is computed at every calendar week of the window that leaves at least two usable weeks on each
  side; the real change week is ranked among them (1 = the largest fall). Neighbouring cutovers share most of their data,
  so a rank is a description of the series, not a p-value.
- **Controls.** Families with no material guard change in the fixed window: weekly range, pooled rate with a Wilson 95% interval,
  and the largest step any cutover produces.
- **Confirmation.** A step "holds" when the upper end of the confirmation weeks' Wilson interval is below the pooled before rate;
  a control "stays within range" when the confirmation rate lies inside its weekly range in the fixed window. Fixed before the
  confirmation weeks were extracted.
- **Rounding.** One rule for every printed percentage and difference: the value is computed from integer counts as an exact
  fraction (a square-root interval end as a 40-digit decimal converted to the exact fraction it represents) and rounded
  half up, so a value exactly halfway goes to the larger number (21 of 40 prints as 53%). Percentages and signed differences
  in this document are copied from the files in `results/`; a test fails if one is not in a results or data file.
- **Guard changes.** `data/guard_changes.csv`: a change counts when a dedicated guard file changed by at least 10 code lines on a
  day, or at least 3 lines about the guard's subject in a file shared with other checks; changes in one ISO week are merged
  into one row. Those thresholds were chosen before looking at any rate. A near miss (9 changed lines on one day for the
  pytest interpreter check) is therefore not in the ledger. Two checks that touch test runs (the bare-interpreter check and
  the live-credentials check) were added to the ledger after the first independent read, which pointed out that the
  pytest narrative left them out; their steps are in the tables and were not part of the fixed-window result at the freeze.

### How the analysis was fixed

The repository's analysis code and configuration were hashed and recorded before the December data were extracted (the
record is kept outside this repository, with file times), and `results/fixed_window/` holds the results of that fixed
analysis. A test checks that every fixed-window step in the final `steps.csv` is unchanged and that `controls.csv` is
identical; the December extraction, the extra suppression and the two checks added to the ledger afterwards changed none of
the earlier results. The guard ids were renamed once by script after the freeze (to generic names) and the configuration
gained those two checks and some labels. Of the four analysis modules, three are byte-identical to the freeze; `data.py`
changed only in the file formats it reads (a column dropped, shares for the model mix, stricter patterns), which the
unchanged results show did not alter a figure.

An earlier, informal analysis of the same data by the author's agent platform had already shown the main patterns (a fall
in pytest failures, a stash decline, steady inline Python) before this repository's analysis was written. **The analysis
was therefore designed after the September to November data had been seen, and those months cannot count as a blind test.**

**The December confirmation is not blind for three series.** While the code was being built, before the freeze record,
throwaway scripts printed week-by-week figures through 2026-12-18 for: pytest commands and `git stash` commands by a plain text
match (counts and failure rates per week, about 12:49 on 2026-12-18, showing a pytest rate of about 4% in 2026-W45 to W49
and the later rise); the file-not-found share of error events per week through W51 (about 12:40, the wrong-folder series);
command and error counts by category and by month over the whole window, without weekly rates; and, for the fixed
window only, pooled counts and failures of `git stash` and tmux over six periods (a script run about 12:54, the look that
designed the period-pool fallback). Nothing at weekly resolution was printed for python `-c`, python from standard input,
pkill/pgrep, tmux, the build tool, npm, curl or psql before the freeze. After that look and before the freeze record, the two stash families were merged, the period-pool fallback
was added, and the analysis modules and configuration were last edited. The reasons recorded for those choices are volumes
in the fixed window, but the record cannot show that the choices were independent of what had been seen. The full
record of events, with file times, is kept outside this repository.

## Failure analysis

What went wrong, or could not be done, while building this.

- **The first extraction was wrong.** The session index stores `git`, `make`, `psql`, `npm`, `python` and `curl` commands as a
  category plus a first argument, not as the command, so the first classifier saw none of them. It was caught by comparing the
  stash count with an earlier analysis and fixed before anything was analysed; a test now covers it.
- **The taxonomy changed once, before the freeze.** `git stash` was first two families (bare, other). The bare family held 15
  commands in the whole fixed window, all failing, so the two were merged into `git_stash`.
- **A fallback was added because of suppression.** Stash and tmux have too few commands for weekly cells after the first
  weeks; the period-pool fallback was added so they could be compared at all, at the price of having no placebo.
- **The earlier internal figures were not reproduced here, and the likely reason is a different table.** The earlier analysis
  reported larger pytest and stash falls and a different inline-Python level. An independent reader found that a plain text
  match on the per-command rows gives about the same as this repository, and that the earlier figures come out of a per-session
  aggregate table that holds about a tenth of the pytest commands and covers other windows. Use the figures here, not those.
- **The confirmation rule was too lenient and the pooled confirmation window hides within-window change.** Both are described
  under point 6. The rule was not changed after the result was seen.
- **Three of the ten guard changes in the fixed window cannot be tested** (2026-W39, W47 and W48 leave fewer than two
  weeks of data on one side), and the three changes in the confirmation weeks are listed in the ledger but not tested.
- **The ledger first left out two checks on test runs.** The first build listed one pytest-related check; a read pointed out
  two more (a bare-interpreter check added in 2026-W40, a live-credentials check added in W44). With them the pytest
  narrative changed from "the fall began before the change" to "the largest steps coincide with two other checks".
- **A suppressed cell could first be recovered by subtraction.** Five weekly cells under 10 could be computed from the `all` row;
  the model mix gave week totals as counts. The mix is now published as whole-percent shares, the `all` row or a neighbouring
  cell is suppressed where a subtraction would work, and `agf check` tests this. The per-cell count of excluded kill-signal exits
  was dropped (one total is in `extraction_counts.csv`) because zero totals would have given its hidden values away.
- **The second record is a different classifier.** The per-call telemetry (from 2026-11-17) agrees with the session index on
  the total number of commands in 2026-W48 to W50 (43,800 against 43,799 in W48) and closely on failures (1,403 against
  1,420 in W48), but its per-family counts differ for every family, pytest included (1,826 calls against 1,293 commands in
  W48, python `-c` 1,037 against 826 in W50), while the rates agree (10.4% in W50 in both). The one reason the record shows
  for weeks both records cover: the index maps a whole compound command to one family by a fixed priority, while the
  second record classifies each call by its own program rules. (The second record also starts on 2026-11-17, which
  matters only for earlier weeks, not for W48 or W50.) Whether sub-agent calls are covered differently was not checked. It is used only as a cross-check, and for the last column that separates errors from blocks.

## What this does not do

- It does not show cause. No intervention was randomised; the guards were not switched on and off, the model and the work mix
  moved, and guard dates are file-level.
- It does not say whether a command was a mistake. An exit code and an error flag are all it has; failing tests, ordinary
  non-zero exits and a guard's own block all count. It holds no output text.
- It does not cover edit-time checks, only checks on shell commands, and one developer's single codebase.
- It cannot be regenerated from this repository: the extraction code and raw records are not published, and the family mapping
  rules are described in prose, not shipped.
- It does not remove all re-identification risk by itself: the cells are counts, small cells are suppressed (with
  neighbours where a subtraction would give one away; failure counts are not protected the same way), and no identifier is
  present, but a reader who knows the developer's habits can learn about those habits. Report anything that looks like more
  than that, privately (`SECURITY.md`).
- Its intervals assume independent commands, and its placebo ranks are descriptive.
- Guard names are generic labels chosen here; the internal files and their rules are not described in detail (one line per check is in `config/analysis.json`).

## Appendix: per model generation (descriptive only)

Sessions with at least one tool call in 2026 (synthetic, heartbeat, probe and duplicate rows excluded); median, then first
to third quartile. The work mix changed over the year, prices changed, and the cost is the logged list-price estimate,
not an invoice. Different sessions, different tasks: these are not a comparison of the models. The same table is printed
by `agf report --models`.

<!-- models:begin -->
| model | sessions | first week | last week | tool calls | turns | output tokens | est. list-price USD |
|---|---|---|---|---|---|---|---|
| Fable (all) | 820 | 2026-W27 | 2026-W51 | 104 (37 to 218) | 129.0 (55.8 to 271.3) | 147245 (60603 to 298780) | 38.96 (17.95 to 102.42) |
| Haiku 4.5 | 20100 | 2026-W13 | 2026-W41 | 2 (2 to 2) | 6.0 (6.0 to 8.0) | 7314 (4961 to 11002) | 0.18 (0.15 to 0.23) |
| Haiku 5.5 | 27 | 2026-W41 | 2026-W48 | 2 (1 to 5) | 2.0 (2.0 to 3.0) | 510 (325 to 786) | 0.01 (0.00 to 0.02) |
| Opus 4.5 | 601 | 2026-W04 | 2026-W07 | 68 (42 to 107) | 119.0 (72.0 to 202.0) | 15457 (6247 to 27415) | 32.53 (17.06 to 54.81) |
| Opus 4.6 | 3022 | 2026-W06 | 2026-W17 | 30 (10 to 72) | 96.0 (47.3 to 178.0) | 12914 (4124 to 28728) | 21.07 (10.70 to 43.01) |
| Opus 4.7 | 755 | 2026-W16 | 2026-W23 | 48 (24 to 84) | 81.0 (39.0 to 126.0) | 46220 (24095 to 74026) | 25.76 (12.64 to 43.39) |
| Opus 4.8 | 15466 | 2026-W23 | 2026-W39 | 31 (12 to 70) | 37.5 (1.0 to 101.0) | 40159 (767 to 150619) | 8.66 (3.58 to 17.46) |
| Opus 5 | 522 | 2026-W31 | 2026-W39 | 67 (32 to 122) | 118.0 (46.0 to 187.5) | 83782 (34035 to 146240) | 13.70 (8.19 to 26.36) |
| Opus 5.5 | 9692 | 2026-W37 | 2026-W51 | 81 (26 to 167) | 50.0 (17.0 to 105.0) | 26994 (4824 to 66590) | 3.91 (1.45 to 7.81) |
| Sonnet (all) | 4908 | 2026-W04 | 2026-W51 | 24 (10 to 51) | 56.0 (23.0 to 128.3) | 31277 (8864 to 77769) | 3.43 (1.59 to 8.25) |
<!-- models:end -->

## How this was written

This code was written with AI coding assistants (Claude Code) on the author's own agent platform, under a person's
direction. The agents ran the evaluation with the commands in this README, and the figures above are copied from the files
those commands wrote. Before release, separate AI review passes read the files (every authored file in full; generated data
by script and by sample), and a person approved the release.

## Issues and pull requests

Bug reports are welcome, with a made-up table that shows the problem and never real data (see
[`SECURITY.md`](https://github.com/plerity/agent-guard-field-data/blob/main/SECURITY.md)). Known problems are in
[`KNOWN_ISSUES.md`](KNOWN_ISSUES.md). This is maintained by one person; there is no promise of support or of a reply time.

## Development

```bash
pip install -e '.[test]'
python -m pytest tests/
```

No mock library is used. The tests build small synthetic trees (invented counts, a copy of the configuration) and also check the
shipped data files, the stored results and the figures in this README.

## Licence

Apache License 2.0; see
[`LICENSE`](https://github.com/plerity/agent-guard-field-data/blob/main/LICENSE) and
[`NOTICE`](https://github.com/plerity/agent-guard-field-data/blob/main/NOTICE).
"Plerity" is a name of Plerity, Inc.; the licence does not grant use of it, and no trademark licence is granted.
