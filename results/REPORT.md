Agent guard field data. Fixed analysis: ISO weeks 2026-W38 to 2026-W48; data through 2026-12-18.
Commands kept: 912387.

## Guards and their dated changes

| guard | what it checks | covers | dated changes in the ledger (week, kind, changed code lines) |
|---|---|---|---|
| check-pytest-interpreter | A check that stops pytest from running outside the project's interpreter. | pytest | 2026-W41 changed (14); 2026-W47 changed (29); 2026-W50 changed (11) |
| check-pytest-live-credentials | A check that refuses to start a test run with live service credentials in its environment. | pytest | 2026-W44 added (334) |
| check-bare-interpreter | A check that refuses a script run through a bare interpreter name where the project's own interpreter is needed. | pytest | 2026-W40 added (351); 2026-W41 changed (342) |
| check-git-stash | A check on git stash that stops a stash from sweeping a working tree shared with other sessions. | git stash (any form) | 2026-W39 changed (5); 2026-W44 changed (6); 2026-W51 changed (12) |
| check-inline-python | A check on inline Python (a -c string or a script from standard input) that refuses multi-line scripts containing comment lines. | python -c, python from stdin | 2026-W51 changed (16) |
| check-pgrep-pattern | A check that stops a pgrep or pkill pattern from matching the agent's own process. | pkill / pgrep | none |
| check-terminal-server-kill | A check that stops a command from killing the shared terminal-multiplexer server. | tmux | 2026-W42 added (593) |
| check-working-folder | A check, run after each command, that tells an agent session when its working folder has moved away from the project root. | file-not-found share of errors | 2026-W42 added (115); 2026-W48 changed (49) |

## Steps at dated guard changes (every agent session)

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

### Same steps, counted in sessions rather than commands (every agent session)

| guard | family | change week | sessions with a failure, before | after | step |
|---|---|---|---|---|---|
| check-bare-interpreter | pytest | 2026-W40 | 53.5% (454/849) | 20.5% (1004/4895) | -33.0 [-36.5, -29.4] |
| check-bare-interpreter | pytest | 2026-W41 | 47.7% (896/1880) | 15.9% (634/3976) | -31.7 [-34.2, -29.2] |
| check-pytest-interpreter | pytest | 2026-W41 | 47.7% (896/1880) | 15.9% (634/3976) | -31.7 [-34.2, -29.2] |
| check-terminal-server-kill | tmux | 2026-W42 | 13.3% (2/15) | 7.7% (1/13) | -5.6 [-31.0, +21.7] |
| check-git-stash | git stash (any form) | 2026-W44 | 65.0% (67/103) | 22.7% (5/22) | -42.3 [-57.5, -19.5] |
| check-pytest-live-credentials | pytest | 2026-W44 | 37.0% (1663/4500) | 10.2% (158/1546) | -26.7 [-28.7, -24.6] |

## Series with no guard change in the fixed window (every agent session)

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

## Confirmation weeks (every agent session)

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

## Steps at dated guard changes (sessions run on Opus 5.5 only)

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

### Same steps, counted in sessions rather than commands (sessions run on Opus 5.5 only)

| guard | family | change week | sessions with a failure, before | after | step |
|---|---|---|---|---|---|
| check-bare-interpreter | pytest | 2026-W40 | 58.1% (176/303) | 21.5% (480/2235) | -36.6 [-42.3, -30.7] |
| check-bare-interpreter | pytest | 2026-W41 | 45.8% (351/766) | 17.5% (317/1809) | -28.3 [-32.2, -24.4] |
| check-pytest-interpreter | pytest | 2026-W41 | 45.8% (351/766) | 17.5% (317/1809) | -28.3 [-32.2, -24.4] |
| check-terminal-server-kill | tmux | 2026-W42 | 16.7% (2/12) | 11.1% (1/9) | -5.6 [-35.1, +29.0] |
| check-git-stash | git stash (any form) | 2026-W44 | 7.7% (2/26) | 29.4% (5/17) | +21.7 [-1.3, +46.1] |
| check-pytest-live-credentials | pytest | 2026-W44 | 35.9% (716/1993) | 11.5% (73/634) | -24.4 [-27.5, -21.0] |

## Series with no guard change in the fixed window (sessions run on Opus 5.5 only)

| family | weeks | pooled rate | Wilson 95% | weekly range | largest step at any cutover |
|---|---|---|---|---|---|
| python -c | 10 | 5.8% (573/9827) | [5.4, 6.3] | 2.6% (W48) to 11.2% (W45) | -2.4 at 2026-W46 (z -2.8) |
| python from stdin | 10 | 4.7% (497/10567) | [4.3, 5.1] | 2.1% (W45) to 8.4% (W39) | -2.6 at 2026-W44 (z -4.7) |
| pkill / pgrep | 9 | 41.5% (118/284) | [36.0, 47.4] | 7.7% (W44) to 76.9% (W40) | -38.0 at 2026-W41 (z -6.1) |
| build tool (make) | 10 | 1.2% (454/36988) | [1.1, 1.3] | 0.9% (W40) to 1.6% (W39) | -0.1 at 2026-W46 (z -0.6) |
| npm / npx / pnpm / yarn | 10 | 2.3% (245/10850) | [2.0, 2.6] | 1.5% (W44) to 3.7% (W47) | +1.4 at 2026-W45 (z 3.6) |
| curl (partly guarded) | 10 | 2.9% (85/2890) | [2.4, 3.6] | 1.3% (W44) to 4.6% (W43) | +0.9 at 2026-W46 (z 0.9) |
| psql | 10 | 4.2% (1303/30886) | [4.0, 4.4] | 3.4% (W46) to 5.2% (W39) | -0.7 at 2026-W45 (z -2.7) |
| everything else | 10 | 4.0% (12448/308209) | [4.0, 4.1] | 3.1% (W45) to 5.0% (W39) | -1.1 at 2026-W44 (z -13.5) |

## Confirmation weeks (sessions run on Opus 5.5 only)

| series | guard | change week | before | after | confirmation weeks | confirmation Wilson 95% | verdict |
|---|---|---|---|---|---|---|---|
| pytest | check-bare-interpreter | 2026-W40 | 22.5% (371/1648, 2 wk pooled) | 9.5% (753/7902, 8 wk pooled) | 8.0% (118/1480, 3 wk pooled) | [6.7, 9.5] | holds |
| pytest | check-bare-interpreter | 2026-W41 | 17.5% (694/3959, 2 wk) | 8.3% (515/6238, 7 wk) | 8.0% (118/1480, 3 wk) | [6.7, 9.5] | holds |
| pytest | check-pytest-interpreter | 2026-W41 | 17.5% (694/3959, 2 wk) | 8.3% (515/6238, 7 wk) | 8.0% (118/1480, 3 wk) | [6.7, 9.5] | holds |
| tmux | check-terminal-server-kill | 2026-W42 | 13.0% (3/23, 4 wk pooled) | 4.3% (1/23, 6 wk pooled) | 6.7% (1/15, 3 wk pooled) | [1.2, 29.8] | does not hold |
| git stash (any form) | check-git-stash | 2026-W44 | 7.7% (2/26, 6 wk pooled) | 29.4% (5/17, 4 wk pooled) | 27.3% (3/11, 3 wk pooled) | [9.7, 56.6] | does not hold |
| pytest | check-pytest-live-credentials | 2026-W44 | 15.2% (1288/8495, 5 wk) | 4.3% (94/2161, 4 wk) | 8.0% (118/1480, 3 wk) | [6.7, 9.5] | holds |
| python -c | - | - | - | - | 2.8% (33/1160, 3 wk) | [2.0, 4.0] | stays within range |
| python from stdin | - | - | - | - | 3.2% (50/1552, 3 wk) | [2.5, 4.2] | stays within range |
| pkill / pgrep | - | - | - | - | 23.8% (19/80, 3 wk) | [15.8, 34.1] | stays within range |
| build tool (make) | - | - | - | - | 1.1% (114/10253, 3 wk) | [0.9, 1.3] | stays within range |
| npm / npx / pnpm / yarn | - | - | - | - | 2.8% (35/1247, 3 wk) | [2.0, 3.9] | stays within range |
| curl (partly guarded) | - | - | - | - | 2.2% (10/448, 3 wk) | [1.2, 4.1] | stays within range |
| psql | - | - | - | - | 4.0% (183/4583, 3 wk) | [3.5, 4.6] | stays within range |
| everything else | - | - | - | - | 3.6% (1451/40603, 3 wk) | [3.4, 3.8] | stays within range |

Rule, fixed in advance: A step 'holds' when the upper end of the confirmation weeks' Wilson 95% interval is below the pooled before rate. A family with no step 'stays within range' when the confirmation rate lies inside the range of its weekly rates in the fixed window.

Note: the wrong-folder rows are not commands. They count file-not-found errors out of the errors that are not guard blocks, from the weekly error file, which starts earlier than the command data.

## Sentences

- pytest, change in 2026-W40: 18.4% of 5173 before, 8.6% of 19457 after, a step of -9.8 points [-10.9, -8.7]; the real week ranks 1 of 7 cutovers.
- pytest, change in 2026-W41: 15.1% of 11652 before, 7.3% of 13979 after, a step of -7.8 points [-8.6, -7.0]; the real week ranks 7 of 7 cutovers. The fall began before the change: the largest fall at any cutover is at 2026-W40 (-9.8 points), earlier than 2026-W41.
- pytest, change in 2026-W41: 15.1% of 11652 before, 7.3% of 13979 after, a step of -7.8 points [-8.6, -7.0]; the real week ranks 7 of 7 cutovers. The fall began before the change: the largest fall at any cutover is at 2026-W40 (-9.8 points), earlier than 2026-W41.
- tmux, change in 2026-W42: 11.1% of 27 before, 3.7% of 27 after, a step of -7.4 points [-24.6, +8.9]; the weekly cells are suppressed, so the sides are period pools and no placebo is possible.
- file-not-found share of errors, change in 2026-W42: 9.0% of 45425 before, 9.4% of 14122 after, a step of +0.4 points [-0.2, +0.9]; the real week ranks 18 of 19 cutovers.
- git stash (any form), change in 2026-W44: 64.4% of 104 before, 22.7% of 22 after, a step of -41.7 points [-56.9, -18.9]; the weekly cells are suppressed, so the sides are period pools and no placebo is possible.
- pytest, change in 2026-W44: 13.4% of 23190 before, 3.7% of 5621 after, a step of -9.7 points [-10.3, -9.0]; the real week ranks 2 of 7 cutovers. The fall began before the change: the largest fall at any cutover is at 2026-W40 (-9.8 points), earlier than 2026-W44.

## Cross-check against the per-call hook telemetry

| week | family | index: commands | index: failures | telemetry: calls | blocked by the concurrency limit | blocked by other checks | errors | rate (blocks and errors) | rate without the concurrency-limit blocks | errors among calls no check blocked |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-W47 | pytest | 2022 | 81 | 153 | 1 | 4 | 5 | 6.5% | 5.9% | 3.4% |
| 2026-W48 | pytest | 1293 | 50 | 1826 | 50 | 18 | 12 | 4.4% | 1.7% | 0.7% |
| 2026-W49 | pytest | 1283 | 50 | 1504 | 34 | 9 | 13 | 3.7% | 1.5% | 0.9% |
| 2026-W50 | pytest | 2012 | 210 | 2214 | 192 | 22 | 16 | 10.4% | 1.9% | 0.8% |
| 2026-W51 | pytest | 1090 | 143 | 1882 | 190 | 82 | 8 | 14.9% | 5.3% | 0.5% |
| 2026-W47 | python -c | 814 | 33 | 118 | 0 | 1 | 0 | 0.8% | 0.8% | 0.0% |
| 2026-W48 | python -c | 391 | 12 | 634 | 0 | 11 | 13 | 3.8% | 3.8% | 2.1% |
| 2026-W49 | python -c | 717 | 22 | 928 | 0 | 14 | 13 | 2.9% | 2.9% | 1.4% |
| 2026-W50 | python -c | 826 | 25 | 1037 | 3 | 16 | 19 | 3.7% | 3.4% | 1.9% |
| 2026-W51 | python -c | 438 | 48 | 878 | 0 | 84 | 23 | 12.2% | 12.2% | 2.9% |
| 2026-W47 | build tool (make) | 5587 | 69 | 859 | 0 | 5 | 10 | 1.7% | 1.7% | 1.2% |
| 2026-W48 | build tool (make) | 4012 | 39 | 6266 | 2 | 24 | 60 | 1.4% | 1.3% | 1.0% |
| 2026-W49 | build tool (make) | 5890 | 47 | 6545 | 0 | 28 | 53 | 1.2% | 1.2% | 0.8% |
| 2026-W50 | build tool (make) | 6938 | 68 | 8001 | 2 | 28 | 79 | 1.4% | 1.3% | 1.0% |
| 2026-W51 | build tool (make) | 4368 | 50 | 7571 | 11 | 32 | 51 | 1.2% | 1.1% | 0.7% |
| 2026-W47 | npm / npx / pnpm / yarn | 2557 | 94 | 84 | 0 | 0 | 5 | 6.0% | 6.0% | 6.0% |
| 2026-W48 | npm / npx / pnpm / yarn | 1965 | 65 | 2299 | 0 | 55 | 18 | 3.2% | 3.2% | 0.8% |
| 2026-W49 | npm / npx / pnpm / yarn | 1218 | 35 | 1313 | 0 | 31 | 13 | 3.4% | 3.4% | 1.0% |
| 2026-W50 | npm / npx / pnpm / yarn | 2164 | 63 | 2328 | 0 | 57 | 12 | 3.0% | 3.0% | 0.5% |
| 2026-W51 | npm / npx / pnpm / yarn | 917 | 24 | 1182 | 0 | 23 | 6 | 2.5% | 2.5% | 0.5% |
| 2026-W47 | curl (partly guarded) | 437 | 23 | 36 | 0 | 0 | 0 | 0.0% | 0.0% | 0.0% |
| 2026-W48 | curl (partly guarded) | 233 | 8 | 335 | 0 | 13 | 3 | 4.8% | 4.8% | 0.9% |
| 2026-W49 | curl (partly guarded) | 307 | 11 | 398 | 0 | 13 | 4 | 4.3% | 4.3% | 1.0% |
| 2026-W50 | curl (partly guarded) | 411 | 20 | 567 | 0 | 17 | 8 | 4.4% | 4.4% | 1.5% |
| 2026-W51 | curl (partly guarded) | 301 | 15 | 514 | 0 | 27 | 3 | 5.8% | 5.8% | 0.6% |
| 2026-W47 | psql | 4346 | 153 | 345 | 0 | 6 | 11 | 4.9% | 4.9% | 3.2% |
| 2026-W48 | psql | 2112 | 73 | 2624 | 0 | 17 | 67 | 3.2% | 3.2% | 2.6% |
| 2026-W49 | psql | 2339 | 77 | 2746 | 0 | 22 | 72 | 3.4% | 3.4% | 2.6% |
| 2026-W50 | psql | 2885 | 88 | 4450 | 0 | 31 | 103 | 3.0% | 3.0% | 2.3% |
| 2026-W51 | psql | 2432 | 110 | 3620 | 1 | 34 | 105 | 3.9% | 3.8% | 2.9% |
| 2026-W47 | all commands | suppressed | suppressed | 4485 | 1 | 65 | 68 | 3.0% | 3.0% | 1.5% |
| 2026-W48 | all commands | 43799 | 1403 | 43800 | 101 | 804 | 515 | 3.2% | 3.0% | 1.2% |
| 2026-W49 | all commands | 40619 | 1230 | 40619 | 62 | 746 | 457 | 3.1% | 3.0% | 1.1% |
| 2026-W50 | all commands | 59289 | 2140 | 59290 | 299 | 1119 | 767 | 3.7% | 3.2% | 1.3% |
| 2026-W51 | all commands | 37001 | 1745 | 49877 | 306 | 1293 | 680 | 4.6% | 4.0% | 1.4% |

## Appendix: per model generation (descriptive only)

Sessions with at least one tool call, 2026, synthetic, heartbeat and probe rows excluded. Median (first quartile to third quartile). The work mix changed over the year, prices changed, and the cost is the logged list-price estimate, not an invoice.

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

## Appendix: which model generation issued the commands, by week (share of commands)

| week | fable-all | haiku-4.5 | haiku-5.5 | opus-4.8 | opus-5 | opus-5.5 | sonnet-all | unresolved |
|---|---|---|---|---|---|---|---|---|
| 2026-W38 | - | 6% | - | 51% | 1% | - | 42% | - |
| 2026-W39 | 2% | 1% | - | 5% | 1% | 53% | 39% | - |
| 2026-W40 | 1% | 1% | - | - | - | 53% | 44% | - |
| 2026-W41 | 2% | 1% | 0% | - | - | 48% | 49% | - |
| 2026-W42 | 1% | - | 2% | - | - | 51% | 46% | - |
| 2026-W43 | 1% | - | 2% | - | - | 58% | 39% | - |
| 2026-W44 | 1% | - | 3% | - | - | 62% | 35% | - |
| 2026-W45 | 0% | - | 2% | - | - | 58% | 40% | - |
| 2026-W46 | 2% | - | 1% | - | - | 67% | 30% | - |
| 2026-W47 | 2% | - | 2% | - | - | 62% | 34% | - |
| 2026-W48 | 6% | - | 2% | - | - | 53% | 39% | 0% |
| 2026-W49 | 11% | - | 4% | - | - | 56% | 30% | - |
| 2026-W50 | 6% | - | 3% | - | - | 39% | 52% | - |
| 2026-W51 | 6% | - | 4% | - | - | 43% | 48% | - |

