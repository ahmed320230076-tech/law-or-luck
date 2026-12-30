"""The experiments: seeds, a quick run, and truths and counts worked out by hand."""

import csv

import numpy as np
import pytest

import common
import evolution
import honest
import museum
import need
import no_law
import run
import signs
import speed
from laworluck.formulas import formulas
from laworluck.museum import BY_KEY, MUSEUM
from laworluck.race import LAW, NO_FORMULA, UNDECIDED, Race
from laworluck.rivals import SIZES

MODULES = (museum, honest, no_law, need, evolution, signs, speed)


def read_rows(folder, name):
    with open(folder / name, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


@pytest.fixture(scope="module")
def quick(tmp_path_factory):
    out = tmp_path_factory.mktemp("quick")
    assert run.main(["--quick", "--processes", "1", "--out", str(out)]) == 0
    return out


def test_every_file_is_written_with_its_columns(quick):
    assert tuple(module.NAME for module in MODULES) == run.NAMES
    files = {file: columns for module in MODULES for file, columns in module.FILES.items()}
    assert {path.name for path in quick.iterdir()} == {*files, "setup.json"}
    for file, columns in files.items():
        rows = read_rows(quick, file)
        assert rows and tuple(rows[0]) == columns, file


def test_the_seeds_are_new_ones():
    """The rules were made with smaller seeds."""
    for module, many in ((honest, 200), (no_law, 60), (need, 40)):
        assert {seed for _, seed in module.jobs(False)} == set(range(1000, 1000 + many))
        assert {seed for _, seed in module.jobs(True)} == {1000, 1001}
    assert evolution.jobs(False)[0] == ("all", 0)
    seeds = [seed for kind, seed in evolution.jobs(False) if kind == "notebook"]
    assert seeds == list(range(1000, 1100))


def test_the_sizes_of_the_full_run():
    assert len(honest.jobs(False)) * len(honest.NOISES) == 2400
    assert len(no_law.jobs(False)) * len(no_law.NOISES) * len(no_law.TRUTHS) == 4860
    assert len(need.jobs(False)) * len(need.NOISES) * len(need.LENGTHS) == 5600
    assert len(museum.jobs(False)) == len(MUSEUM) == 11
    assert [job[0] for job in signs.jobs(False)] == list(signs.CHANGES)
    assert speed.jobs(False)[-1] == (5, 2)


# What the experiments share.


def test_places_look_like_a_table():
    rng = np.random.default_rng(3)
    everything = np.concatenate([common.places(rng, n) for n in (3, 20, 20, 20)])
    assert everything.min() >= 1 and everything.max() <= 10
    assert all(float(f"{x:.3g}") == x for x in everything)
    x = common.places(rng, 20)
    assert np.all(np.diff(x) > 0)
    # even in ln x: as many between 1 and 10^0.5 as beyond
    assert (
        0.4 < np.mean(np.concatenate([common.places(rng, 20) for _ in range(50)]) < 10**0.5) < 0.6
    )


def test_later_places():
    new = common.later_places(np.random.default_rng(1), np.array([1.0, 2.0, 4.0]))
    assert 1 <= new[0] <= 4 and new[1:].tolist() == [6.0, 12.0]


def test_inside_the_range():
    x = np.array([1.0, 2.0, 3.0, 5.0, 8.0])
    verdict = Race(x).judge(3 * x**2 * np.exp([0.01, -0.01, 0.005, -0.004, 0.002]))
    low, middle, high, _ = (float(v[0]) for v in verdict.forecast([6.0]))
    assert low < 108 < high
    new = np.full(5, 6.0)
    z = np.log([low * 0.999, low * 1.001, middle, high * 0.999, high * 1.001])
    assert common.inside(verdict, new, z) == [0, 1, 1, 1, 0]
    z[2] = np.nan
    assert common.inside(verdict, new, z) == [0, 1, None, 1, 0]


def test_the_shape_of_a_law():
    race = Race([1.0, 2.0, 3.0, 5.0])
    assert common.shape_of(race, np.log(7 * race.x**1.5)) is not None
    k = common.shape_of(race, np.log(7 * race.x**1.5))
    assert race.formulas.name(race.rows[k]) == "x ^ (3 / 2)"
    assert common.shape_of(race, np.log(race.x**1.51)) is None


# The museum.


def test_the_laws_of_the_museum_are_in_the_race():
    for one in MUSEUM:
        if one.law:
            race = Race(one.x)
            logs = np.log(museum.law_values(one.law, race.x))
            assert common.shape_of(race, logs) is not None, one.key


def test_the_museum_by_another_way(quick):
    rows = [row for row in read_rows(quick, "museum.csv") if row["exhibit"] == "balmer"]
    assert [row["known"] for row in rows] == ["3", "4"]
    one = BY_KEY["balmer"]
    verdict = Race(one.x).judge(one.y)
    assert rows[1]["verdict"] == verdict.verdict == LAW
    assert float(rows[1]["share"]) == pytest.approx(verdict.share, abs=1e-6)
    assert rows[1]["law_share"] == rows[1]["share"]  # the best formula is Balmer's own
    assert rows[1]["fits"] == "1"
    later = read_rows(quick, "museum_later.csv")
    assert len(later) == 5
    for row in later:
        hit = float(row["low"]) <= float(row["true"]) <= float(row["high"])
        assert int(row["inside"]) == hit


# Truths.


def test_honest_draws_what_the_program_assumes():
    rng = np.random.default_rng(5)
    race = Race(common.places(rng, 5))
    new = common.later_places(rng, race.x)
    kinds, lengths, sizes = [], [], []
    for _ in range(600):
        kind, truth, logs = honest.draw(rng, race, new, 0.01)
        assert np.all(np.isfinite(logs[:5])) and len(logs) == 8
        kinds.append(kind)
        if kind == "formula":
            k = common.shape_of(race, logs[:5])
            assert k is not None
            lengths.append(sum(c.isdigit() or c == "x" for c in truth))
        if kind == "any smooth curve":
            sizes.append(np.ptp(logs) / 0.01)
    names = {rival.name for rival in race.rivals}
    assert set(kinds) == {"formula", *names}
    # A shape without a value at some x is drawn again, so a little less than half are formulas.
    assert 0.35 < kinds.count("formula") / 600 < 0.55
    assert all(kinds.count(name) > 35 for name in names)
    assert {1, 2, 3, 4, 5} == set(lengths) and lengths.count(5) < 0.35 * len(lengths)
    assert max(sizes) > 1e4 and min(sizes) < 10  # curves of every size that the program knows
    assert SIZES.max() == 1e6


def test_no_law_has_no_law_in_it():
    x = np.linspace(1, 10, 40)
    for name, make in no_law.TRUTHS.items():
        for seed in range(20):
            y = make(np.random.default_rng(seed), x)
            assert np.all(np.isfinite(y) & (y > 0)), name
            assert np.ptp(np.log(y)) > 0.05, name
    assert tuple(no_law.TRUTHS)[:4] == no_law.IN_THE_RACE
    a_line = no_law.a_line(np.random.default_rng(1), x)
    assert np.allclose(np.diff(a_line, 2), 0)
    assert np.allclose(np.diff(np.log(no_law.growth(np.random.default_rng(1), x)), 2), 0)
    assert np.allclose(np.diff(1 / no_law.a_hyperbola(np.random.default_rng(1), x), 2), 0)
    slopes = np.diff(np.log(no_law.a_power(np.random.default_rng(1), x))) / np.diff(np.log(x))
    assert np.ptp(slopes) < 1e-9 and 0.5 < slopes[0] < 3


def test_a_random_walk_goes_from_place_to_place_whatever_the_order():
    """The later numbers come after the known ones in the list, but the walk follows x."""
    x = np.array([1.0, 9.0, 10.0, 5.0, 30.0])
    walks = np.log([no_law.a_random_walk(np.random.default_rng(s), x) for s in range(3000)])
    for a, b in ((0, 3), (3, 1), (1, 2), (2, 4)):  # neighbours in x
        assert np.var(walks[:, b] - walks[:, a]) == pytest.approx(np.log(x[b] / x[a]), rel=0.1)


def test_need_counts_only_the_right_law(quick):
    assert need.found({"verdict": LAW, "right": 1})
    assert not need.found({"verdict": LAW, "right": 0})
    assert not need.found({"verdict": UNDECIDED, "right": 1})
    for row in read_rows(quick, "need.csv"):
        assert int(row["right"]) == (row["rank"] == "1")
        length = sum(c.isdigit() or c == "x" for c in row["truth"])
        assert length == int(row["length"])


# Evolution, other choices, time.


def test_trying_all_finds_the_formula_of_the_notebook():
    method, _, found, _, _, tried, name = evolution.try_all()
    assert (method, found) == ("all", 1) and tried > 10_000
    x = np.linspace(-2, 2, 9)
    y = eval(name.replace("^", "**"), {"__builtins__": {}}, {"x": x})
    assert np.allclose(
        y / (x**3 + x**2 + x + (x == 0)), y[0] / (x[0] ** 3 + x[0] ** 2 + x[0]) * (x != 0)
    )


def test_a_winner_of_the_evolution_has_its_share_in_the_race(quick):
    rows = read_rows(quick, "evolution_museum.csv")
    assert {row["exhibit"] for row in rows} == set(evolution.EXHIBITS)
    kepler = next(row for row in rows if row["seed"] == "1000" and row["exhibit"] == "kepler")
    one = BY_KEY["kepler"]
    best = Race(one.x).judge(one.y).top(1)[0]
    assert (kepler["rank"], float(kepler["share"])) == ("1", pytest.approx(best.share, abs=1e-6))
    assert float(kepler["error"]) == pytest.approx(best.error, abs=1e-6)


def test_every_change_changes_one_thing():
    for change, (of_list, of_race) in signs.CHANGES.items():
        parts = 2 if change == "length up to 4, numbers 1 to 9" else 1
        assert len(of_list) + len(of_race) == (0 if change == signs.OURS else parts), change
    assert signs.CHANGES["without ^"][0] == {"signs": "+-*/"}


def test_the_plain_choice_is_that_of_the_museum(quick):
    ours = [row for row in read_rows(quick, "signs.csv") if row["change"] == signs.OURS]
    for row in ours:
        one = BY_KEY[row["exhibit"]]
        assert row["verdict"] == Race(one.x).judge(one.y).verdict
    assert {row["verdict"] for row in ours} <= {LAW, NO_FORMULA, UNDECIDED}


def test_speed_counts_the_list(quick):
    rows = read_rows(quick, "speed.csv")
    assert [row["length"] for row in rows] == ["1"] * 3 + ["2"] * 3 + ["3"] * 3
    assert int(rows[-1]["shapes"]) == len(formulas(3)) == 329
    assert all(float(row["seconds_y"]) > 0 for row in rows)
