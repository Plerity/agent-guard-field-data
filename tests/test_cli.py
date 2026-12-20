import csv
import os
from pathlib import Path
import subprocess
import sys

import pytest

from agf import __version__, cli, data, demo, report

from .support import REPO, WEEKS, family_row, make_root, step_series


def synthetic(tmp_path: Path, with_confirmation: bool = False) -> Path:
    rows = step_series((200, 1000), (50, 1000), 4, "pytest")
    rows += [family_row(w, "make", 1000, 12) for w in WEEKS]
    if with_confirmation:
        rows += [family_row(w, "pytest", 1000, 40) for w in ("2026-W49", "2026-W50", "2026-W51")]
        rows += [family_row(w, "make", 1000, 12) for w in ("2026-W49", "2026-W50", "2026-W51")]
    ledger = [["check-pytest-interpreter", "2026-W42", "changed", 20]]
    return make_root(tmp_path, rows, ledger=ledger)


def run(args: list[str], capsys: pytest.CaptureFixture[str]) -> tuple[int, str, str]:
    code = cli.main(args)
    out = capsys.readouterr()
    return code, out.out, out.err


def test_check_reports_every_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, out, _ = run(["check", "--root", str(root)], capsys)
    assert code == 0 and out.rstrip().endswith("ok") and "guard_changes.csv: 1 changes" in out


def test_report_prints_the_step_and_the_control(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, out, _ = run(["report", "--root", str(root)], capsys)
    assert code == 0
    assert "check-pytest-interpreter" in out and "-15.0" in out
    assert "make" in out and "weekly range" in out
    assert "placebo rank" in out or "placebo" in out


def test_report_write_stores_every_results_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    out_dir = tmp_path / "out"
    code, _, _ = run(["report", "--root", str(root), "--write", str(out_dir)], capsys)
    assert code == 0
    names = sorted(p.name for p in out_dir.iterdir())
    assert names == ["README_TABLE.md", "REPORT.md", "controls.csv", "demo_replay.txt", "steps.csv", "weekly_rates.csv"]
    with (out_dir / "steps.csv").open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    tested = [r for r in rows if r["status"] == "tested"]
    # the fixture holds no Opus 5.5 rows, so only the all-sessions step is testable
    assert [(r["scope"], r["basis"]) for r in tested] == [("all", "weekly")]
    assert {r["status"] for r in rows} == {"tested", "not_testable"}


def test_no_confirmation_file_without_confirmation_weeks(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    run(["report", "--root", str(root), "--write", str(tmp_path / "o")], capsys)
    assert not (tmp_path / "o" / "confirmation.csv").exists()
    root2 = synthetic(tmp_path / "w", with_confirmation=True)
    run(["report", "--root", str(root2), "--write", str(tmp_path / "o2")], capsys)
    assert (tmp_path / "o2" / "confirmation.csv").is_file()


def test_weekly_table_marks_the_change_week(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, out, _ = run(["report", "--root", str(root), "--weekly", "pytest"], capsys)
    line = next(ln for ln in out.splitlines() if ln.startswith("2026-W42"))
    assert "check-pytest-interpreter changed" in line


def test_placebo_command_lists_every_cutover(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, out, _ = run(["placebo", "--root", str(root), "--guard", "check-pytest-interpreter", "--family", "pytest"], capsys)
    assert code == 0 and out.count("| 2026-W") == 7 and "real change week" in out


def test_unknown_family_and_scope_are_clean_errors(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, _, err = run(["report", "--root", str(root), "--weekly", "nope"], capsys)
    assert code == 2 and err.startswith("agf:")
    code, _, err = run(["report", "--root", str(root), "--scope", "nope"], capsys)
    assert code == 2 and "unknown scope" in err


def test_missing_root_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, _, err = run(["check", "--root", str(tmp_path / "nowhere")], capsys)
    assert code == 2 and "config/analysis.json" in err


def test_a_broken_file_gives_exit_2_and_no_traceback(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    (root / "data" / "weekly_family.csv").write_text("week\n", encoding="utf-8")
    code, out, err = run(["report", "--root", str(root)], capsys)
    assert code == 2 and "Traceback" not in err and out == ""


def test_demo_replay_equals_a_fresh_render(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    (root / "results").mkdir()
    run(["report", "--root", str(root), "--write", str(root / "results")], capsys)
    _, fresh, _ = run(["demo", "--root", str(root)], capsys)
    _, replay, _ = run(["demo", "--root", str(root), "--replay"], capsys)
    assert fresh == replay == demo.render(root)


def test_demo_replay_reads_no_data_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    (root / "results").mkdir()
    (root / "results" / "demo_replay.txt").write_text("stored text\n", encoding="utf-8")
    for f in (root / "data").iterdir():
        f.unlink()
    code, out, _ = run(["demo", "--root", str(root), "--replay"], capsys)
    assert code == 0 and out == "stored text\n"


def test_demo_replay_without_a_stored_copy_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, _, err = run(["demo", "--root", str(root), "--replay"], capsys)
    assert code == 2 and "no stored demo" in err


def test_version_and_module_entry_point() -> None:
    res = subprocess.run([sys.executable, "-m", "agf", "--version"], capture_output=True, text=True, cwd=REPO, check=False, timeout=60)
    assert res.returncode == 0 and __version__ in res.stdout


def test_results_are_rebuilt_identically(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    run(["report", "--root", str(root), "--write", str(tmp_path / "a")], capsys)
    run(["report", "--root", str(root), "--write", str(tmp_path / "b")], capsys)
    for p in (tmp_path / "a").iterdir():
        assert p.read_bytes() == (tmp_path / "b" / p.name).read_bytes()


def test_compute_marks_a_tree_with_confirmation_weeks(tmp_path: Path) -> None:
    res = report.compute(synthetic(tmp_path, with_confirmation=True))
    assert res.has_confirmation
    verdicts = {(c.family, c.verdict) for c in res.confirmations if c.scope == "all"}
    assert ("pytest", "holds") in verdicts and ("make", "stays within range") in verdicts


def test_data_module_reports_what_it_loaded(tmp_path: Path) -> None:
    assert data.check_tree(synthetic(tmp_path))[0].startswith("config:")


def test_check_reports_the_privacy_result(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    code, out, _ = run(["check", "--root", str(root)], capsys)
    assert code == 0 and "privacy: no suppressed command count is fixed" in out


def test_report_write_to_a_file_path_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    target = tmp_path / "a_file"
    target.write_text("x", encoding="utf-8")
    code, _, err = run(["report", "--root", str(root), "--write", str(target)], capsys)
    assert code == 2 and err.startswith("agf: cannot read or write a file") and "Traceback" not in err


def test_report_write_to_an_unwritable_folder_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0o500)
    try:
        if os.access(locked, os.W_OK):
            pytest.skip("this account can write to a read-only folder")
        code, _, err = run(["report", "--root", str(root), "--write", str(locked / "out")], capsys)
        assert code == 2 and err.startswith("agf: cannot read or write a file")
    finally:
        locked.chmod(0o700)


@pytest.mark.parametrize(
    "extra",
    [["--guard", "no-such-check", "--family", "pytest"], ["--guard", "check-pytest-interpreter", "--family", "nope"], ["--guard", "check-pytest-interpreter", "--family", "pytest", "--scope", "bogus"]],
)
def test_placebo_with_an_unknown_name_is_a_clean_error(tmp_path: Path, capsys: pytest.CaptureFixture[str], extra: list[str]) -> None:
    root = synthetic(tmp_path)
    code, out, err = run(["placebo", "--root", str(root), *extra], capsys)
    assert code == 2 and err.startswith("agf: unknown") and out == ""


def test_a_closed_pipe_ends_quietly_not_with_an_error(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = synthetic(tmp_path)

    def broken(*_args: object, **_kwargs: object) -> str:
        raise BrokenPipeError

    monkeypatch.setattr(report, "full_report", broken)
    code, out, err = run(["report", "--root", str(root)], capsys)
    assert code == 0 and err == "" and out == ""


def test_a_real_closed_pipe_leaves_standard_error_empty(tmp_path: Path) -> None:
    root = synthetic(tmp_path)
    proc = subprocess.Popen(
        [sys.executable, "-m", "agf", "report", "--root", str(root)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=REPO,
        env={**os.environ, "PYTHONPATH": str(REPO / "src"), "PYTHONDONTWRITEBYTECODE": "1"},
    )
    assert proc.stdout is not None and proc.stderr is not None
    proc.stdout.read(1)
    proc.stdout.close()
    err = proc.stderr.read()
    proc.stderr.close()
    proc.wait(timeout=60)
    assert b"Traceback" not in err and b"agf:" not in err and b"BrokenPipe" not in err
