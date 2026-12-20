# Security

## Reporting a problem

Please report a suspected vulnerability, or any file in this repository that holds something it should not (see
below), privately, through this repository's "Report a vulnerability" button (GitHub private vulnerability
reporting), and not in a public issue.

Do not paste real data into an issue, a pull request or a report. To show a problem with the code, use a made-up
table of the same shape, as the tests do.

## What this repository holds, and what it must not

The repository holds derived aggregates only: weekly counts per command family, a ledger of guard changes at week
precision, per-model-generation medians and a second set of weekly counts. A cell with fewer than 10 commands is
published as `suppressed`, and a neighbouring cell or total is hidden too where a subtraction would give the small one
away (`agf check` verifies this for command counts, through the weekly `all` rows and the period pools; failure counts are not protected the same way). The files hold no command text, prompt, transcript, file path, working folder, session
id, client or company identifier, commit id or subject, host name, user name or internal file name. `agf check`
refuses a data file in which any cell holds a character outside letters, digits, `_`, `.` and `-`, and the tests
require every cell to be a number, a week, a date or a word from a closed list.

If you find anything in the data that identifies a person, a company, a machine or a piece of work, report it
privately as described above. Please do not copy it into a public place.

## What the code does

`agf` reads the files under the folder you point it at (default: the current folder) and writes only where you ask
(`agf report --write DIR`). It opens no network connection and starts no other program. It does not execute or
evaluate anything it reads from the data files.

## Supported versions

The latest release.
