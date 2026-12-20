# Known issues in 0.1.0

Problems the author knows about and has not fixed, in rough order of how much they matter to a reader of the results.
Those that change what a figure means are also stated beside the figure in the README; the rest are listed here only.

## About what the numbers can mean

1. **No causal reading.** The data are observational, from one developer and one codebase. The model, the work mix and the
   other checks changed during the window; none of that is controlled.
2. **Three checks on test runs changed in five weeks.** The interpreter check (2026-W41), a bare-interpreter check (W40) and a
   live-credentials check (W44) all touch pytest runs, and the largest pytest steps coincide with the other two. The data
   cannot say which, if any, moved the failure rate.
3. **The confirmation rule is lenient.** A step "holds" when the confirmation interval is below the pooled before rate, not
   when it stays near the after rate. The pytest steps "hold" at 9.2% although the rate in the week just before the
   confirmation window was 3.9%. The rule was fixed before the confirmation weeks were extracted and not changed after.
4. **Pooling the confirmation weeks hides change inside them.** Inline `python -c` is "within range" for 2026-W49 to W51 taken
   together although its last week is 11.0%.
5. **A guard's own block counts as a failure.** A rise can mean a new or changed check, not a worse agent; a fall can mean a
   command stopped being tried. The data cannot tell those apart except in the cross-check for 2026-11-17 onward.
6. **Analysis designed after seeing the data, and the confirmation is not blind for three series.** See "How the analysis was
   fixed" in the README: weekly figures through 2026-12-18 for pytest, `git stash` and the file-not-found series were seen
   before the analysis record was frozen.
7. **The earlier internal figures were not reproduced.** This repository's pytest falls are smaller and its inline-Python level
   is different. An independent reader traced the earlier figures to a per-session aggregate table that holds about a tenth of
   the pytest commands; that was not confirmed against the earlier script.

## About the method

8. **Intervals assume independent commands.** Commands in a session are correlated. The session-level table is a partial
   remedy, not a correction.
9. **Placebo ranks are descriptive.** Neighbouring cutovers share data; with 6 to 19 cutovers a rank cannot be a p-value.
10. **Suppression removes the series that matter most for stash and tmux.** Both fall under 10 commands in most weeks, so
    their steps use period pools and have no placebo. Some cells above 10 are also suppressed so that a smaller neighbour cannot
    be computed by subtraction (about ten cells; `data/extraction_counts.csv`).
11. **Failure counts of suppressed cells are not protected.** The guarantee `agf check` tests is about command counts. A
    published total of zero failures says every cell inside it had none, and a hidden cell's failure count can be bounded
    by a published failure total.
12. **Family mapping is by rules, not by meaning.** A compound command takes the first family in a fixed order, so a failure is
    attributed to the whole command, not to the segment that failed. Commands given to another program (`bash -c`, `ssh`)
    are not looked into. The rules are not published as code.
13. **The tmux family is much wider than its check.** The check stops one subcommand; the family is every tmux command.
    Likewise inline Python: the check refuses multi-line scripts with comment lines, the family is every `python -c`.
14. **pkill/pgrep failures are mostly "nothing matched".** `pgrep` exits 1 for that, and the harness flags it. The family is
    volatile for that reason, not because of agent mistakes.
15. **curl, npm, the build tool and the python families are not untouched.** Checks on outbound fetches block a few in a
    hundred curl calls each week; checks other than the concurrency limit block about 2 in 100 npm calls; the
    bare-interpreter check added in 2026-W40 also reaches `python -c` and standard-input runs. The fixed-window series cannot
    separate blocks from errors; the cross-check's last column can, from 2026-11-17.
16. **The wrong-folder series is a proxy.** It counts file-not-found errors, from a different record (error events, with
    their own categories, which changed over time) than the command counts, and starts earlier.
17. **Signal exits are excluded only where an exit code was recorded.** That is about a third of failures; 629 commands carry
    a kill-signal code (the total is in `extraction_counts.csv`; the per-cell column was dropped). Kill-signal failures
    with no recorded code stay in the failures; how many there are cannot be bounded (only the
    629 coded signal exits are known; the other failures carry no code).

## About what is in the ledger

18. **Thresholds decide what is a "dated change".** A dedicated guard file must change by at least 10 code lines on one day (3
    matching lines in a shared file). A change of 9 lines to the interpreter check on one day just missed. The thresholds were
    set before any rate was looked at, and no other value was tried.
19. **Not every relevant check is in the ledger.** The host-wide limit on concurrent heavy commands is not; it appears only in
    the cross-check. The bare-interpreter check is attached to pytest only, although it also reaches inline Python.
20. **Dates are file-level and in UTC weeks.** A change late on a Sunday and one early on Monday are in different weeks; two
    changes in the same week cannot be told apart.

## About the data

21. **Partial weeks.** 2026-W38 starts on Monday 2026-09-14 but the per-command records begin on Saturday 2026-09-19; 2026-W49
    (2026-11-30 to 12-06) is a full week entirely after the fixed window; 2026-W51 ends on a Friday and is about a quarter
    short in the session index (sessions still open are indexed when they end).
22. **Two stores.** The per-model medians come from a different store than the command counts, and sessions are not matched
    between them. A re-extraction moves a few medians slightly as open sessions are updated.
23. **Opus 5.5 is not alone in its sessions.** The "Opus 5.5 only" scope selects sessions by the model recorded for the
    session; sub-agents run other models.
24. **Session counts are session-weeks, and the floor is on commands.** A session in two weeks is counted twice, and a few
    published cells hold fewer than 10 sessions but at least 10 commands. The model-mix file reports shares in whole percent.
25. **One local non-Claude model** issued 161 commands in 2026-W48 (the `unresolved` mix group), so "Claude Code sessions" is
    not exact for those.
26. **Cost is an estimate** (logged list price), not an invoice.

## About the code

27. **Tested on few interpreter versions.** The suite was run on Python 3.12.3 on the author's machine and, before release, on the
    latest patch of each of Python 3.11 to 3.14 as GitHub's runner builds them. Windows and macOS have not been tried. The
    GitHub workflow in this repository had not run when this was written.
28. **No type information is shipped.** `mypy` on its default settings reports 26 errors in `analysis.py` and `report.py`, mostly
    keyword-dictionary patterns; there is no `py.typed` file.
29. **`agf` has no schema check for the results files**, only for the data files; a hand-edited results file is caught only
    by the test that recomputes it.
30. **The README figure test is weak.** It fails if a percentage or signed difference in the prose appears in no results or
    data file, but passes if a wrong one happens to equal a figure that exists elsewhere. The two README tables and the
    appendix are compared with the generated ones exactly.
31. **The privacy check is bounded, and some small details are left.** It assumes only that a hidden count is at least 1, so it
    would miss, for example, two hidden cells whose published sum is 18 if an attacker also knew both are under 10. A check on a
    family or week that is not a change week still exits 0 with "no tested step". The Opus-only bare-interpreter W40 row shows
    "2 wk pooled" although only one week had commands. **The check models only part of the sums.** `agf check` runs a linear and an interval check over the weekly `all` rows and the period pools. It proves that no
    command count is fixed by those equations; it cannot rule out an attack that uses outside information.
