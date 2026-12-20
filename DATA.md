# Data dictionary

Every file under `data/` is a derived aggregate. `agf check` validates all of them. A cell shown as `suppressed` stands
for fewer than 10 commands, or for a neighbour hidden with such a cell (see "Suppression"). No rate is ever computed from
it. Weeks are ISO weeks in UTC (`2026-W41` starts on Monday 2026-10-05). The first per-command week (`2026-W38`, from
Monday 2026-09-14) holds data only from Saturday 2026-09-19, when the records begin; `2026-W51` ends on the Friday the
extraction ran.

## What is counted

The unit is one shell command issued by a coding agent (Claude Code) in one developer's working environment, from the
session index of that environment. Commands typed by the developer, commands from heartbeat or probe sessions, and 22
repeated tool-use ids are left out (the counts are in `extraction_counts.csv`).

**Failure.** The agent harness marked the command's result as an error and the command was not stopped by a signal.
That includes a failing test run, a command that exited non-zero for an ordinary reason (`pgrep` exits 1 when nothing
matches), and a command a check refused to run (a guard's own block). It excludes commands that ended with exit code 130,
137 or 143 (interrupt, kill, terminate) **where an exit code was recorded**, which is the case for about a third of failures;
those commands stay in the denominator. Their total is in `extraction_counts.csv` (`signal_exits_total`); there is no
per-cell column. A failure cannot be split further from these files alone.

**Command families** (a fixed list; `config/analysis.json`). The extractor, which is not part of this repository, maps each
raw command to one family in memory and writes only the family-level counts. A command touching several families
takes the first in this order: `git_stash` (any `git stash` form), `pytest` (`pytest`, `py.test`, `python -m pytest`),
`python_c` (`python -c`), `python_stdin` (python reading a script from standard input), `pkill_pgrep`, `tmux`, `make`,
`npm` (npm, npx, pnpm, yarn), `curl`, `psql`, `other`. The mapping looks through the usual wrappers (`cd ... &&`,
`timeout`, environment assignments, `uv run`), ignores quoted text and here-document bodies, and does not look inside a
command given to another program (`bash -c`, `ssh`). A command that merely mentions a word (for example `grep pytest`)
is not counted in its family. `all` is every command; `other` is everything not in the list.

**Scopes.** `all` is every agent session. `opus_5_5` is the sessions whose main model was Claude Opus 5.5, between 39% and
67% of the commands from 2026-W39 on (`weekly_model_mix.csv` gives the share for every week; Sonnet sessions issued most
of the rest). Sub-agents inside those sessions may run other models.

**Guard ids** (`guard_changes.csv`, `config/analysis.json`) are generic labels chosen for this repository, one per check.

## Suppression

A weekly family cell with fewer than 10 commands is written with every count `suppressed`. Two more rules keep a hidden
count from being computed from what is published:

* where exactly one family cell of a week is hidden, that week's `all` row is hidden too (otherwise the cell is the
  difference of the `all` row and the other families);
* where a period pool (a sum of weekly cells) would give away the one hidden week inside it, or a chain of such sums would,
  the smallest published weekly cell of the same family is hidden as well.

So a `suppressed` cell is not always a small one. The model mix is published as whole-percent shares, not counts, for the
same reason (counts per model group add up to the week's total). `agf check` rebuilds the weekly `all` rows and the period pools as equations
over the hidden counts and fails if any hidden command count is fixed exactly by them, by linear algebra or by interval
propagation with every hidden count at least 1 (`src/agf/privacy.py`). The guarantee is about command counts only; see
"What this does not do" in the README.

A family and week with no row at all means no commands (an absent cell is zero, which is how the pool and `all` sums
reconcile). The check models command counts only, not the session or failure columns, and assumes only that a hidden
count is at least 1.

## Files

| file | rows | columns |
|---|---|---|
| `weekly_family.csv` | week x scope x family | `commands`; `failures`; `sessions` (distinct sessions with at least one command in the family that week); `sessions_with_failure` |
| `period_pools.csv` | a run of weeks x scope x family | the same counts pooled over `first_week` to `last_week`; published only for the two sides of each guard change inside the fixed window (the change week itself dropped) and for the confirmation weeks, so a series whose weekly cells are suppressed can still be compared. Sessions are summed over weeks (session-weeks). There is no pool for `all`, and a pool of no commands is not written. |
| `weekly_errors.csv` | week | `errors` (all error events in the session index that week, any tool), `guard_blocks` (the ones a check refused), `file_not_found`. The wrong-folder series is `file_not_found` out of `errors - guard_blocks`. Starts at 2026-W26, earlier than the command data. |
| `guard_changes.csv` | one dated change (one row per check and ISO week) | generic `guard_id`; `week`; `kind` (`added`: the check's file first appears in the window; `changed`); `changed_lines`. A change is listed when a dedicated check file changed by at least 10 code lines (blank and comment lines excluded) on one day, or, for a file shared with other checks, at least 3 code lines about the check's subject changed on one day; several days of one week are summed. The week is the ISO week of the change. Dates come from the files' version history and are file-level: they say when a file changed, not when the agent first met the new behaviour. |
| `weekly_model_mix.csv` | week x model generation | `share_pct`: the generation's share of that week's commands in whole percent (rounded half up; `suppressed` when the generation issued fewer than 10; `unresolved`: no usable model name) |
| `models_summary.csv` | model generation | for sessions in 2026 with at least one tool call (synthetic, heartbeat, probe and duplicate rows excluded): session count, first and last week, and the first quartile, median and third quartile of tool calls, turns, output tokens and the logged list-price cost estimate (US dollars). A different store from the command data. |
| `telemetry_crosscheck.csv` | week x family | from a second per-call record that starts on 2026-11-17: `calls`, calls blocked by the host-wide limit on concurrent heavy commands, calls blocked by any other check, calls that ended in an error. Families: pytest, `python_c`, make, npm, curl, psql, and all calls. |
| `extraction_counts.csv` | item | how many rows were seen and kept, the last day included, the total of kill-signal exits, and how many cells and rows were hidden only to protect a neighbour |

## What the files do not contain

No command text, argument, prompt, transcript, file path, working folder, session id, tool-use id, client or company
identifier, commit id or subject, host name, user name, or the name of any internal file.
