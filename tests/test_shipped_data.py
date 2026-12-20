"""Tests on the files this repository ships: they must load, match the stored results, and carry no free text."""

import csv
from pathlib import Path
import re

from agf import data, demo, report

from .support import REPO

DATA = REPO / "data"
RESULTS = REPO / "results"
FAMILY_FILE = DATA / "weekly_family.csv"


def test_shipped_data_passes_the_check() -> None:
    assert data.check_tree(REPO)[-1].startswith("extraction_counts.csv")


def test_every_data_cell_is_a_number_a_week_or_a_known_word() -> None:
    cfg = data.load_config(REPO)
    words = {"suppressed", "added", "changed", "unresolved", *cfg.families, *cfg.scopes, *cfg.guards, *cfg.models}
    words |= {"data_through_day", "commands_kept", "rows_in_window", "excluded_operator_typed", "excluded_duplicate_tool_use_id", "excluded_heartbeat_synthetic_or_probe", "cells_hidden_to_protect_a_neighbour", "signal_exits_total"}
    shape = re.compile(r"^(\d+(\.\d+)?|\d{4}-W\d\d|\d{4}-\d\d-\d\d)$")
    for path in sorted(DATA.glob("*.csv")):
        with path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        for row in rows[1:]:
            for cell in row:
                assert shape.match(cell) or cell in words, f"{path.name}: unexpected cell shape"


def test_no_published_cell_is_below_the_floor() -> None:
    cfg = data.load_config(REPO)
    with FAMILY_FILE.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["commands"] != "suppressed":
                assert int(row["commands"]) >= cfg.min_cell


def test_stored_results_equal_a_fresh_computation(tmp_path: Path) -> None:
    written = report.write_results(REPO, tmp_path)
    assert written, "nothing written"
    for path in written:
        assert path.read_bytes() == (RESULTS / path.name).read_bytes(), f"{path.name} is stale: run `agf report --write results`"
    assert (tmp_path / "demo_replay.txt").exists() is False  # written by the CLI, not by write_results
    assert (RESULTS / "demo_replay.txt").read_text(encoding="utf-8") == demo.render(REPO)


def test_every_percentage_and_signed_difference_in_the_readme_comes_from_a_results_file() -> None:
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    prose = re.sub(r"```.*?```", "", readme, flags=re.S)  # command listings
    prose = re.sub(r"`[^`]*`", "", prose)  # inline code
    prose = re.sub(r"<!-- results:begin -->.*?<!-- results:end -->", "", prose, flags=re.S)  # checked by equality below
    prose = re.sub(r"<!-- models:begin -->.*?<!-- models:end -->", "", prose, flags=re.S)
    pool = "\n".join(p.read_text(encoding="utf-8") for p in sorted(RESULTS.glob("*")) if p.is_file() and p.suffix in {".md", ".txt", ".csv"})
    pool += "\n" + "\n".join(p.read_text(encoding="utf-8") for p in sorted(DATA.glob("*.csv")))
    tokens = set(re.findall(r"(?<![\w.])\d+\.\d+%", prose)) | set(re.findall(r"(?<![\w.])[-+]\d+\.\d+", prose))
    assert tokens, "the check found no figures: its pattern is broken"
    missing = [t for t in sorted(tokens) if not re.search(r"(?<![\w.])" + re.escape(t.rstrip("%")) + r"(?![\w.]|\d)", pool)]
    assert not missing, f"README figures with no results-file source: {missing}"


def test_readme_models_block_is_the_generated_one() -> None:
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- models:begin -->\n(.*?)\n<!-- models:end -->", readme, re.S)
    assert m, "README has no models block"
    assert m.group(1).strip() == report.models_table(REPO).strip()


ADDED_AFTER_FREEZE = {"check-pytest-live-credentials", "check-bare-interpreter"}


def _csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_later_data_changed_no_fixed_window_result() -> None:
    """The December weeks, the hiding of extra cells and the two checks added to the ledger after the freeze left every
    fixed-window result as it was (the guard ids were renamed once, by script, in the stored fixed-window files)."""
    fixed = _csv_rows(RESULTS / "fixed_window" / "steps.csv")
    final = _csv_rows(RESULTS / "steps.csv")

    def key(r: dict[str, str]) -> tuple[str, str, str, str]:
        return (r["guard_id"], r["family"], r["scope"], r["change_week"])

    final_by_key = {key(r): r for r in final}
    for row in fixed:
        assert final_by_key[key(row)] == row, f"fixed-window step changed: {key(row)}"
    extra = {r["guard_id"] for r in final if key(r) not in {key(f) for f in fixed}}
    assert extra <= ADDED_AFTER_FREEZE, f"unexpected new steps for {extra}"
    assert (RESULTS / "controls.csv").read_bytes() == (RESULTS / "fixed_window" / "controls.csv").read_bytes()


def test_hiding_extra_cells_removed_only_cells_that_are_now_suppressed() -> None:
    from agf import privacy

    fixed = _csv_rows(RESULTS / "fixed_window" / "weekly_rates.csv")
    final = [r for r in _csv_rows(RESULTS / "weekly_rates.csv") if r["week"] <= "2026-W48"]

    def key(r: dict[str, str]) -> tuple[str, str, str]:
        return (r["week"], r["scope"], r["family"])

    columns = ["failures", "commands", "rate_pct", "wilson_low_pct", "wilson_high_pct"]
    fixed_by_key = {key(r): r for r in fixed}
    for row in final:
        assert [row[c] for c in columns] == [fixed_by_key[key(row)][c] for c in columns], f"changed: {key(row)}"
    _cells, _pools, _totals, hidden, _hp = privacy.published_structure(REPO, data.load_config(REPO))
    gone = {key(r) for r in fixed} - {key(r) for r in final}
    assert all(k[0:1] + k[1:2] + k[2:3] in {(w, s, f) for (s, w, f) in hidden} or k[2] == "all" for k in gone)


def test_steps_file_matches_its_documented_columns() -> None:
    with (RESULTS / "steps.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert rows and {"placebo_rank", "placebo_cutovers", "basis", "fall_began_before_change"} <= set(rows[0])
    for r in rows:
        if r["status"] == "tested" and r["basis"] == "weekly":
            assert 1 <= int(r["placebo_rank"]) <= int(r["placebo_cutovers"])
