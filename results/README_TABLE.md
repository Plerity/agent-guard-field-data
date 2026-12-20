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
