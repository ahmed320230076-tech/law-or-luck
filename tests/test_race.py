"""Shares, verdicts and forecasts."""

from math import log

import numpy as np
import pytest

from laworluck.formulas import formulas
from laworluck.museum import BALMER, BY_KEY, KEPLER, MUSEUM
from laworluck.race import LAW, NO_FORMULA, UNDECIDED, Problem, Race
from laworluck.rivals import rivals


@pytest.fixture(scope="module")
def squares():
    """x^2 at eight places."""
    x = np.array([1.1, 1.7, 2.6, 3.2, 4.9, 6.0, 7.7, 9.5])
    return x, Race(x)


def noisy(values, size, seed=0):
    return values * np.exp(size * np.random.default_rng(seed).normal(size=len(values)))


def test_a_square_is_a_law_and_a_sine_is_not(squares):
    x, race = squares
    verdict = race.judge(noisy(7 * x**2, 0.001))
    assert verdict.verdict == LAW
    share, name, unit, error = verdict.top(1)[0]
    assert name == "x * x" and share > 0.9
    assert unit == pytest.approx(7, rel=0.002) and 0.0003 < error < 0.003
    more = np.linspace(1, 10, 15)
    sine = noisy(3 + more + np.sin(more), 0.001)
    assert Race(more).judge(sine).verdict == NO_FORMULA
    assert race.judge(noisy(7 * x**2, 0.3)).verdict == UNDECIDED


def test_the_shares_add_up(squares):
    x, race = squares
    verdict = race.judge(noisy(x**1.7031, 0.01))
    assert verdict.shares.sum() + verdict.rivals.sum() == pytest.approx(1)
    top = verdict.top(20)
    assert [row.share for row in top] == sorted((row.share for row in top), reverse=True)
    assert top[0].share == verdict.share == verdict.shares.max()


@pytest.mark.parametrize("unit", [1e-30, 3.0, -5.0, 1e200])
def test_the_unit_does_not_matter(squares, unit):
    x, race = squares
    y = noisy(1 + x, 0.02)
    one, other = race.judge(y), race.judge(unit * y)
    assert np.allclose(one.shares, other.shares, rtol=1e-9)
    assert np.allclose(one.rivals, other.rivals, rtol=1e-9)
    assert other.top(1)[0].unit == pytest.approx(unit * one.top(1)[0].unit)
    a, b = one.forecast([12.0]), other.forecast([12.0])
    if unit > 0:
        assert np.allclose(np.array(a[:3]) * unit, b[:3])
    else:  # the lower end of negative numbers is the upper end of their sizes
        assert np.allclose(np.array([a.high, a.middle, a.low]) * unit, b[:3])


def test_the_order_does_not_matter(squares):
    x, race = squares
    y = noisy(1 + x, 0.02)
    turned = np.random.default_rng(1).permutation(len(x))
    other = Race(x[turned]).judge(y[turned])
    assert np.allclose(race.judge(y).shares, other.shares, rtol=1e-9)
    assert np.allclose(race.judge(y).rivals, other.rivals, rtol=1e-6)


def test_by_hand():
    """Length 1 only: the shapes 1 and x, a quarter of the chance each, and the five rivals."""
    x, y = np.array([1.0, 2, 4]), np.array([1.0, 2.2, 3.9])
    race = Race(x, formulas(1))
    verdict = race.judge(y)
    z = np.log(y) - np.log(y).mean()
    errors = [z @ z, ((np.log(x) - np.log(x).mean() - z) ** 2).sum()]
    weights = [0.25 / S for S in errors]  # S ^ (-(3 - 1) / 2)
    weights += [0.1 * np.exp(rival.weight(z)) for rival in rivals(x)]
    shares = np.array(weights) / sum(weights)
    assert np.allclose(verdict.shares, shares[:2])
    assert np.allclose(verdict.rivals, shares[2:])


def test_the_chance_beforehand():
    x = np.array([1.5, 2, 4, 7])
    race = Race(x)
    chance = np.exp(race.chance)
    length = race.formulas.length_of[race.rows]
    per_length = race.formulas.per_length
    for n in range(1, 6):
        assert np.allclose(chance[length == n], 0.5 / 5 / per_length[n - 1])
    assert np.exp(race.rival_chance) == pytest.approx(0.1)
    other = Race(x, half=0.8, without=("any line",))
    assert np.allclose(np.exp(other.chance), chance * 1.6)
    assert np.exp(other.rival_chance) == pytest.approx(0.2 / 4)
    assert "any line" not in [rival.name for rival in other.rivals]


def test_formulas_without_a_value_or_with_two_signs_are_out():
    race = Race([1.0, 2, 3])
    names = {race.formulas.name(k) for k in race.rows}
    assert "x * x" in names
    assert not {"x - 2", "x - 3", "1 / (x - 2)", "(x - 4) ^ (1 / 2)", "(1 - x) ^ x"} & names
    assert np.all(np.isfinite(race.logs))
    late = Race([5.0, 6, 9])
    k = [late.formulas.name(k) for k in late.rows].index("4 - x")  # negative everywhere
    assert late.judge([2.0, 4, 10]).row(k).unit == pytest.approx(-2)


def test_the_forecast_reaches_its_chances(squares):
    x, race = squares
    verdict = race.judge(noisy(2 + 3 * x, 0.05))
    new = np.array([5.0, 14.0, 40.0])
    f = verdict.forecast(new)
    assert np.all(f.low < f.middle) and np.all(f.middle < f.high)
    for end, chance in ((f.low, 0.05), (f.middle, 0.5), (f.high, 0.95)):
        assert np.allclose(verdict.below(new, end), chance, atol=1e-6)
    assert np.all((f.without >= 0) & (f.without <= 1))
    assert np.diff(np.log(f.high / f.low))[-1] > 0  # farther away it knows less


def test_candidates_that_end_are_left_out():
    """1 / x falls; some falling lines reach 0 before x = 60."""
    x = np.array([10.0, 14, 17, 21, 26])
    verdict = Race(x).judge(noisy(40 - x, 0.02))
    f = verdict.forecast([60.0])
    assert f.without[0] > 0.3
    assert f.low[0] > 0


def test_the_sample_stands_for_all():
    """The forecast with 400 formulas and a sample against the one with every formula."""
    race = Race(KEPLER.x)
    y = noisy(np.array(KEPLER.y), 0.1)
    short, full = race.judge(y), race.judge(y)
    full._some = lambda: (full.order, full.shares[full.order])
    a, b = short.forecast([15.0, 30.0]), full.forecast([15.0, 30.0])
    assert np.allclose(a[:3], b[:3], rtol=2e-3)


def test_logs_are_the_same_numbers(squares):
    x, race = squares
    y = noisy(x**3, 0.01)
    a, b = race.judge(y), race.judge(np.log(y), logs=True)
    assert np.allclose(a.shares, b.shares)
    assert a.below([11.0], [1400.0]) == pytest.approx(b.below([11.0], [log(1400)], logs=True))


@pytest.mark.parametrize(
    "x, words",
    [
        ([1, 2], "at least three"),
        ([1, 2, -3], "greater than 0"),
        ([1, 2, 0], "greater than 0"),
        ([1, 2, np.nan], "greater than 0"),
        ([2, 2, 2], "the same"),
        (np.arange(1, 102), "at most 100"),
    ],
)
def test_wrong_x(x, words):
    with pytest.raises(Problem, match=words):
        Race(x, formulas(2))


@pytest.mark.parametrize("y", [[1, 2, 0], [0, -1, -2], [1, 2, -1], [1, 2, np.inf], [1, 2]])
def test_wrong_y(y):
    with pytest.raises(Problem):
        Race([1, 2, 3], formulas(2)).judge(y)


@pytest.mark.parametrize("new", [[-1], [2, 0], [2, np.inf]])
def test_wrong_new_x(new):
    with pytest.raises(Problem, match="greater than 0"):
        Race([1, 2, 3], formulas(2)).judge([1, 2, 3]).forecast(new)


def test_the_same_x_twice():
    verdict = Race([1, 2, 2, 5]).judge([3.0, 6.1, 5.9, 15])
    assert verdict.top(1)[0].name == "x"


def honest_case(rng, race, new):
    """A truth drawn as the program assumes it, with numbers and one later number: ln y."""
    places = np.append(race.x, new)
    while True:
        if rng.random() < 0.5:
            n = rng.integers(1, 6)
            of_length = np.flatnonzero(race.formulas.length_of == n)
            values = race.formulas.values(places, [rng.choice(of_length)])[0]
            if np.all(np.isfinite(values)) and (np.all(values > 0) or np.all(values < 0)):
                truth = np.log(np.abs(values))
                break
        else:
            rival = race.rivals[rng.integers(4)]  # the smooth curve is tested by itself
            most = rival.most(np.zeros(1))
            truth = rival.curve(np.array([[rng.uniform(-most, most)]]), places)[0]
            if np.all(np.isfinite(truth)):
                break
    return truth + 0.01 * rng.normal(size=len(places))


def test_the_ranges_are_honest():
    """300 truths drawn from the program's own assumptions: 90% of the later numbers are inside
    the 90% range. 260 to 281 of 300 is what luck allows (about 1 in 20 outside)."""
    rng = np.random.default_rng(5)
    race = Race([1.0, 1.9, 3.1, 5.2, 8.8])
    inside = 0
    for _ in range(300):
        z = honest_case(rng, race, 13.0)
        chance = race.judge(z[:-1], logs=True).below([13.0], z[-1:], logs=True)[0]
        inside += 0.05 <= chance <= 0.95
    assert 258 <= inside <= 282


def test_the_verdicts_of_the_museum():
    found = {e.key: Race(e.x).judge(e.y) for e in MUSEUM}
    laws = {key for key, verdict in found.items() if verdict.verdict == LAW}
    none = {key for key, verdict in found.items() if verdict.verdict == NO_FORMULA}
    assert laws - {"boyle"} == {"balmer", "kepler-modern"}
    assert 0.85 < found["boyle"].share < 0.95  # on the border
    assert none == {"galileo-free", "population"}
    assert found["boyle"].top(1)[0].name == "1 / x"
    assert found["kepler"].top(1)[0].name == found["kepler-modern"].top(1)[0].name == "x ^ (3 / 2)"


def test_the_museum_is_typed_right():
    """Count, first, last and sum of every table, from the sources."""
    sums = {
        "boyle": (25, 48, 12, 29.125, 117.5625, 1537.6875),
        "kepler": (6, 0.389, 9.510, 87.77, 10759.2, 16456.49),
        "kepler-modern": (6, 0.3871, 9.53707, 87.9693, 10755.699, 16453.4252),
        "galileo-shelf": (5, 1000, 300, 1500, 800, 6140),
        "galileo-free": (7, 1000, 100, 573, 253, 3038),
        "coulomb": (3, 36, 8.5, 36, 575.5, 755.5),
        "titius": (6, 1, 7, 57.9, 1432.0, 2754.2),
        "balmer": (4, 3, 6, 6562.10, 4101.2, 19864.14),
        "moseley": (10, 20, 30, 3.368, 1.445, 21.457),
        "kleiber": (13, 679, 0.150, 8274, 19.5, 26320.9),
        "population": (10, 1750, 1960, 791, 3026, 18212),
    }
    later = {"kepler": 90877.183, "kepler-modern": 90877.183, "titius": 7796.1, "balmer": 19254}
    later |= {"moseley": 28.90, "population": 42154}
    assert list(sums) == [e.key for e in MUSEUM]
    for e in MUSEUM:
        assert len(e.x) == len(e.y)
        assert (len(e.x), e.x[0], e.x[-1], e.y[0], e.y[-1]) == sums[e.key][:5], e.key
        assert sum(e.y) == pytest.approx(sums[e.key][5]), e.key
        assert sum(one.y for one in e.later) == pytest.approx(later.get(e.key, 0)), e.key
        assert e.source.startswith("https://") and e.note
        assert all(one.year >= e.year or e.key == "kepler-modern" for one in e.later), e.key


def test_balmer_with_three_lines():
    verdict = Race(BALMER.x[:3]).judge(BALMER.y[:3])
    assert verdict.verdict == LAW and verdict.top(1)[0].name == "x / (x - (4 / x))"
    f = verdict.forecast([BALMER.x[3]])
    assert f.low[0] < BALMER.y[3] * 1.001 and f.high[0] > BALMER.y[3] * 0.999
    assert BY_KEY["balmer"] is BALMER
