"""The frame: the command line, the processes and the files. Small stand-ins take the place of
the experiments."""

import csv
import json
import multiprocessing
import sys

import pytest

import run

FAKE = """
import time

NAME = "{name}"
FILES = {{"{name}.csv": ("setting", "seed", "text")}}


def jobs(quick):
    return [(setting, seed) for setting in ("b", "a") for seed in range(2 if quick else 6)]


def run(setting, seed, quick):
    time.sleep(0.02 * (2 - seed % 3))  # so that later jobs can finish first
    return {{"{name}.csv": [(setting, seed, setting + ', "x", ' + str(seed))]}}
"""


@pytest.fixture
def fakes(tmp_path, monkeypatch):
    """Two made-up experiments; the second measures time, so it runs alone."""
    modules = tmp_path / "modules"
    modules.mkdir()
    for name in ("fake_one", "fake_alone"):
        (modules / f"{name}.py").write_text(FAKE.format(name=name), encoding="utf-8")
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(modules))
    monkeypatch.setattr(run, "NAMES", ("fake_one", "fake_alone"))
    monkeypatch.setattr(run, "ALONE", ("fake_alone",))
    return tmp_path


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.reader(file))


def test_the_command_line(tmp_path, capsys):
    assert run.parse([]).names == list(run.NAMES) and run.NAMES[-1] == "speed" == run.ALONE[0]
    assert run.parse(["--only", "speed,museum"]).names == ["museum", "speed"]
    assert run.parse([]).processes == 4 and run.parse([]).out.name == "results"
    assert run.parse(["--quick"]).out.name == "results_quick"
    (tmp_path / "file").write_text("", encoding="utf-8")
    wrong = {
        ("--only", "museum,nothing"): "unknown experiment: nothing",
        ("--processes", "0"): "at least 1",
        ("--out", str(tmp_path / "file")): "is a file, not a folder",
    }
    for argv, message in wrong.items():
        with pytest.raises(SystemExit) as stop:
            run.parse(list(argv))
        assert stop.value.code == 2 and message in capsys.readouterr().err


def test_what_measures_time_runs_alone(fakes, monkeypatch):
    asked = []
    real = run.start_workers
    monkeypatch.setattr(run, "start_workers", lambda many: asked.append(many) or real(many))
    assert run.main(["--quick", "--processes", "2", "--out", str(fakes / "out")]) == 0
    assert asked == [2, 1]
    setup = json.loads((fakes / "out" / "setup.json").read_text(encoding="utf-8"))
    assert [setup[name]["processes"] for name in run.NAMES] == [2, 1]


def test_the_rows_stay_in_job_order_and_commas_stay_in_one_cell(fakes):
    for processes in (1, 2):
        out = fakes / str(processes)
        argv = ["--processes", str(processes), "--out", str(out)]
        assert run.main(argv) == 0
    for name in ("fake_one.csv", "fake_alone.csv", "setup.json"):
        assert b"\r" not in (fakes / "2" / name).read_bytes()
    rows = read_rows(fakes / "2" / "fake_one.csv")
    assert rows == read_rows(fakes / "1" / "fake_one.csv")
    assert rows[0] == ["setting", "seed", "text"]
    assert rows[1:] == [[s, str(k), f'{s}, "x", {k}'] for s in ("b", "a") for k in range(6)]
    assert not list((fakes / "2").glob("*.new"))


def test_results_that_arrive_out_of_order_are_put_in_order(fakes, monkeypatch):
    monkeypatch.setattr(run, "finished", lambda jobs, pool: map(run.run_job, jobs[::-1]))
    rows = run.run_experiment("fake_one", True, None)["fake_one.csv"]
    assert [row[:2] for row in rows] == [("b", 0), ("b", 1), ("a", 0), ("a", 1)]


@pytest.mark.parametrize("processes", [1, 2])
def test_a_failing_job_is_named_and_the_old_files_stay(fakes, capsys, processes):
    module = fakes / "modules" / "fake_one.py"
    broken = FAKE.format(name="fake_one").replace(
        "    time.sleep", "    if (setting, seed) == ('a', 1):\n        1 / 0\n    time.sleep"
    )
    module.write_text(broken, encoding="utf-8")
    out = fakes / "out"
    out.mkdir()
    (out / "fake_one.csv").write_text("old\n", encoding="utf-8")
    assert run.main(["--quick", "--processes", str(processes), "--out", str(out)]) == 1
    message = capsys.readouterr().err
    assert "fake_one failed for setting a, seed 1: ZeroDivisionError" in message
    assert "The files of fake_one were not changed." in message
    assert (out / "fake_one.csv").read_text(encoding="utf-8") == "old\n"
    assert not (out / "setup.json").exists()


def test_a_row_of_the_wrong_length_changes_nothing(fakes):
    (fakes / "fake_one.csv").write_text("old\n", encoding="utf-8")
    with pytest.raises(ValueError, match="a row has 2 values"):
        run.write_files(fakes, "fake_one", {"fake_one.csv": [("a", 1)]})
    assert (fakes / "fake_one.csv").read_text(encoding="utf-8") == "old\n"


def test_values_in_the_files():
    values = (1 / 3, 7, None, "a b", 5.96e-5, True)
    assert [run.cell(v) for v in values] == ["0.333333", "7", "", "a b", "0.000060", "True"]


def test_setup_keeps_the_other_entries(tmp_path):
    (tmp_path / "setup.json").write_text('{"other": {"seconds": 1}}', encoding="utf-8")
    run.note_setup(tmp_path, "museum", {"quick": True, "processes": 3, "seconds": 2.5})
    setup = json.loads((tmp_path / "setup.json").read_text(encoding="utf-8"))
    assert setup["other"] == {"seconds": 1}
    assert setup["museum"]["processes"] == 3 and setup["museum"]["quick"]
    assert setup["museum"]["cores"] and setup["museum"]["numpy"] != "not installed"
    assert run.version("no-such-package-here") == "not installed"


def test_workers_are_started_with_spawn(monkeypatch):
    asked = []

    class Context:
        def Pool(self, processes, initializer):
            asked.append((processes, initializer))
            return "pool"

    monkeypatch.setattr(multiprocessing, "get_context", lambda how: asked.append(how) or Context())
    assert run.start_workers(1) is None and asked == []
    assert run.start_workers(3) == "pool"
    assert asked == ["spawn", (3, run.ignore_ctrl_c)]
