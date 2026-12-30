"""The command, with good and with hostile files; and the evolution of the notebook."""

import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

import laworluck
from laworluck import cli, report
from laworluck.evolution import OUR_SIGNS, evolve, free_unit_error, notebook, text, values
from laworluck.museum import KEPLER, MUSEUM
from laworluck.race import Problem, Race
from laworluck.read import read


@pytest.fixture
def run(capsys, tmp_path):
    def go(*words, content=None):
        if content is not None:
            path = tmp_path / "numbers.csv"
            path.write_bytes(content if isinstance(content, bytes) else content.encode())
            words = (str(path), *words)
        code = cli.main([*words, *(() if "museum" in words[:1] else ())])
        out = capsys.readouterr()
        return code, out.out, out.err

    return go


SQUARES = "x,y\n" + "".join(f"{x},{3 * x * x}\n" for x in (1, 2, 3, 5, 7))


def test_a_file(run):
    code, out, err = run("--at", "10, 20", "--length", "3", content=SQUARES)
    assert (code, err) == (0, "")
    assert "5 numbers." in out
    assert "LAW: y = 3.000 * (x * x) has over 99.9% of all." in out
    assert "x = 10: 300.0 (90% of the forecasts: 300.0 to 300.0)" in out
    assert "x = 20: 1,200 (" in out


def test_a_short_file_is_used_as_it_is(run):
    assert "sample" not in run("--length", "2", content=SQUARES)[1]


def test_the_list_of_formulas(run):
    _, out, _ = run("--show", "2", "--length", "3", content="1,2\n2,3.1\n3,3.9\n4,5.2\n")
    assert len(re.findall(r"y = [\d.]+ \* ", out)) == 2
    assert "all other formulas together" in out and "any line" in out
    _, out, _ = run("--show", "0", "--length", "3", content="1,2\n2,3.1\n3,3.9\n4,5.2\n")
    assert "y = " not in out


@pytest.mark.parametrize(
    "content, words",
    [
        ("", "is empty"),
        ("\n\n", "is empty"),
        ("1;2\n2;3\n3;4\n", "put commas"),
        ("1\n2\n3\n", "two columns"),
        ("1,2\n2,3\n", "at least three"),
        ("x,y\n1,2\n2,3\n", "at least three"),
        ("1,2\n2,three\n3,4\n", "line 2: 'three' is not a number"),
        ("1,2\n2,\n3,4\n", "line 2: no value for y"),
        ("1,2\n2\n3,4\n", "line 2: no value for y"),
        ("1,2\n0,3\n3,4\n", "line 2: every x"),
        ("1,2\n-1,3\n3,4\n", "line 2: every x"),
        ("1,2\n2,-3\n3,4\n", "line 2: every y"),
        ("1,2\n2,0\n3,4\n", "line 2: every y"),
        ("1,2\n2,nan\n3,4\n", "'nan' is not a number"),
        ("1,2\n2,inf\n3,4\n", "'inf' is not a number"),
        ("1,2\n1,3\n1,4\n", "all x are the same"),
        (b"\xff\xfe1\x00", "not a text file"),
        ('1,2\n2,"3\n3,4\n', "line"),
    ],
)
def test_hostile_files(run, content, words):
    code, out, err = run("--length", "2", content=content)
    assert code == 2 and out == ""
    assert words in err and err.startswith("law-or-luck: ") and err.count("\n") == 1


@pytest.mark.parametrize(
    "options, words",
    [
        (["--at", "3,x"], "--at"),
        (["--at", "-3"], "--at"),
        (["--at", "0"], "--at"),
        (["--at", ""], "--at"),
        (["--length", "6"], "--length"),
        (["--length", "0"], "--length"),
        (["--show", "-1"], "--show"),
        (["--x", "a"], "no column 'a'"),
        (["--x", "y"], "the same column"),
        (["--what"], "--help"),
    ],
)
def test_wrong_options(run, options, words):
    code, out, err = run(*options, content=SQUARES)
    assert code == 2 and out == "" and words in err


def test_no_such_file_and_no_such_exhibit(run):
    assert run("nothing.csv")[0] == 2
    code, _, err = run("museum", "newton")
    assert code == 2 and "no 'newton'" in err and "balmer" in err


def test_columns_by_title(tmp_path):
    path = tmp_path / "wide.csv"
    path.write_text("\ufeffname,speed,time\na,3,1\nb,5,2\n\nc,9,4\n", encoding="utf-8")
    with pytest.raises(Problem, match="'a' is not a number"):
        read(path)
    x, y, lines = read(path, "time", "speed")
    assert x.tolist() == [1, 2, 4] and y.tolist() == [3, 5, 9] and lines == 3
    path.write_text("a,a\n1,2\n", encoding="utf-8")
    with pytest.raises(Problem, match="more than one column"):
        read(path, "a", "b")
    path.write_text("1,2\n", encoding="utf-8")
    with pytest.raises(Problem, match="no line with titles"):
        read(path, "a", "b")


def test_a_long_file_gives_an_even_sample(run, tmp_path):
    path = tmp_path / "long.csv"
    order = np.random.default_rng(0).permutation(np.arange(1, 1002))
    path.write_text("".join(f"{k},{2 * k}\n" for k in order), encoding="utf-8")
    x, y, lines = read(path)
    assert lines == 1001 and len(x) == 100 and np.array_equal(y, 2 * x)
    assert x[0] == 1 and x[-1] == 1001
    assert set(np.diff(x)) == {10, 11}
    code, out, _ = run(str(path), "--length", "2")
    assert code == 0 and "The file has 1,001 numbers. Used is an even sample of 100." in out


def test_the_museum(run):
    code, out, _ = run("museum")
    assert code == 0 and all(e.key in out and e.name in out for e in MUSEUM)
    code, out, _ = run("museum", "titius", "--length", "3")
    assert code == 0
    assert "What came later: " in out and "1846, Neptune: x = 9, y = 4,515." in out
    code, out, _ = run("museum", "kleiber", "--length", "3")
    assert "What came later" not in out and "Source: https://" in out


def test_numbers_in_words():
    assert [
        report.show(v) for v in (30820.4, 4.7351, 0.00024512, 0.123456, 1e9, 1e-9, 0, -5.5)
    ] == [*("30,820", "4.735", "0.0002451", "0.1235", "1.000e+09", "1.000e-09", "0", "-5.500")]
    assert [report.percent(v) for v in (1, 0.99951, 0.9994, 0.5, 0.0004, 0)] == [
        *("over 99.9%", "over 99.9%", "99.9%", "50.0%", "under 0.1%", "under 0.1%")
    ]


def test_the_sentences_of_the_three_verdicts():
    race = Race(KEPLER.x)
    x = race.x
    first = [report.verdict_lines(race.judge(y))[0] for y in (x**2, x, 3 + np.sin(5 * x))]
    assert first[0].startswith("LAW: y = 1.000 * (x * x) has ")
    assert first[1].startswith("LAW: y = 1.000 * x has ")
    assert first[2].startswith(("NO SHORT FORMULA", "UNDECIDED"))
    noise = np.exp(np.random.default_rng(0).normal(size=6))
    assert report.verdict_lines(race.judge(noise * x))[0].startswith("UNDECIDED")


def test_the_command_as_a_program(tmp_path):
    path = tmp_path / "n.csv"
    path.write_text(SQUARES, encoding="utf-8")
    command = [sys.executable, "-m", "laworluck", str(path), "--length", "2"]
    env = os.environ | {"PYTHONPATH": str(Path(laworluck.__file__).parent.parent)}
    done = subprocess.run(command, capture_output=True, text=True, timeout=60, env=env)
    assert done.returncode == 0 and "LAW" in done.stdout and done.stderr == ""


# The evolution.


def test_the_notebook_seed():
    winner = notebook(42)
    assert winner.formula == "x * (x + (((x * x) + x) + (1 - x)))"  # saved in the notebook
    assert winner.error < 1e-12 and winner.looked_at == 40 * 36
    assert winner == notebook(42)
    assert list(winner.history) == sorted(winner.history, reverse=True)
    assert notebook(1).history != winner.history


def test_evolution_with_a_free_unit():
    winner = evolve(KEPLER.x, KEPLER.y, 3)
    x, y = np.array(KEPLER.x), np.array(KEPLER.y)
    ratio = np.log(y / np.abs(values(winner.tree, x)))
    assert winner.error == pytest.approx(np.var(ratio))
    assert set(winner.formula) <= set("x1234 +-*/^()")
    assert free_unit_error(("-", "x", 2), x, y, OUR_SIGNS) == 1e9  # it changes its sign
    assert free_unit_error(("/", "x", 2), x, 5 * x, OUR_SIGNS) == pytest.approx(0, abs=1e-20)


def test_trees_as_text():
    assert text(("*", "x", ("+", 1, "x"))) == "x * (1 + x)"
    x = np.array([0.0, 2.0])
    assert values(("/", 1, "x"), x, safe=True).tolist() == [1.0, 0.5]
