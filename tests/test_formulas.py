"""The list of formulas against independent ways to count and to calculate."""

from decimal import Decimal, getcontext
from fractions import Fraction
from itertools import combinations_with_replacement, product

import numpy as np
import pytest

from laworluck.formulas import Formulas, formulas

# 13 places at which exact fractions are compared. Two quotients of polynomials of a degree of at
# most 4 that agree at more than 8 places are the same. No short formula is 0 at such odd places.
EXACT = [Fraction(1009 + 2 * k, 97 * (k + 1)) for k in range(13)]


def by_fractions(length):
    """(different formulas, shapes of each length) for + - * /, by exact arithmetic."""
    levels, seen, shapes, per_length = [], set(), set(), []

    def keep(values, level):
        if values is None or any(v is None for v in values) or 0 in values or values in seen:
            return
        seen.add(values)
        level.append(values)
        shapes.add(tuple(v / values[0] for v in values))

    def divide(a, b):
        return tuple(p / q for p, q in zip(a, b))  # no value here is 0

    for n in range(1, length + 1):
        level, before = [], len(shapes)
        if n == 1:
            for c in (1, 2, 3, 4):
                keep(tuple([Fraction(c)] * len(EXACT)), level)
            keep(tuple(EXACT), level)
        for a in range(1, n // 2 + 1):
            for f, g in product(levels[a - 1], levels[n - a - 1]):
                keep(tuple(p + q for p, q in zip(f, g)), level)
                keep(tuple(p - q for p, q in zip(f, g)), level)
                keep(tuple(q - p for p, q in zip(f, g)), level)
                keep(tuple(p * q for p, q in zip(f, g)), level)
                keep(divide(f, g), level)
                keep(divide(g, f), level)
        levels.append(level)
        per_length.append(len(shapes) - before)
    return len(seen), per_length


def test_the_count_without_powers_is_exact():
    different, per_length = by_fractions(4)
    ours = Formulas(4, signs="+-*/")
    assert (ours.different, ours.per_length.tolist()) == (different, per_length)


def test_the_count_with_powers_is_exact_for_short_formulas():
    """Every formula up to length 3, worked out with 50 digits. All places are above 4, so that
    x - 4 has every power; the first one is the largest test place of the list, where nothing may
    be beyond 10^100: that leaves out x ^ (x ^ x)."""
    getcontext().prec = 50
    places = [Decimal(p) for p in ("4.186260", "4.0371", "4.0913", "4.1507")]
    leaves = [tuple(Decimal(c) for _ in places) for c in (1, 2, 3, 4)] + [tuple(places)]

    def pairs(first, second):
        for f, g in product(first, second):
            for a, b in ((f, g), (g, f)):
                yield tuple(p + q for p, q in zip(a, b))
                yield tuple(p - q for p, q in zip(a, b))
                yield tuple(p * q for p, q in zip(a, b))
                if min(map(abs, b)) > Decimal("1e-30"):
                    yield tuple(p / q for p, q in zip(a, b))
                if min(a) > 0:
                    yield tuple((q * p.ln()).exp() for p, q in zip(a, b))

    def known(rows):
        """The different ones: equal to 30 digits is equal."""
        low, high = Decimal("1e-30"), Decimal("1e100")
        fine = (v for v in rows if all(low < abs(p) < high for p in v))
        return {tuple(f"{p:.30e}" for p in v): v for v in fine}

    two = known([*leaves, *pairs(leaves, leaves)])
    three = known([*two.values(), *pairs(leaves, two.values())])
    positive = sum(min(v) > 0 for v in three.values())
    longer = Formulas(4)  # of its last length it keeps shapes only, of the others everything
    names = [longer._name(k, outer=True) for k in range(longer._start[3])]
    V = np.array([evaluate(name, [float(p) for p in places]) for name in names])
    assert np.sum(np.all(V > 0, axis=1)) == positive > 700


def evaluate(name, x):
    """A small independent evaluator: Python's own."""
    code = compile(name.replace("^", "**"), "formula", "eval")
    out = []
    for value in x:
        try:
            result = eval(code, {"__builtins__": {}}, {"x": float(value)})
            out.append(np.nan if isinstance(result, complex) else float(result))
        except (ZeroDivisionError, OverflowError):
            out.append(np.nan)
    return out


def test_values_are_what_the_names_say():
    ours = formulas()
    rng = np.random.default_rng(1)
    which = np.sort(rng.choice(len(ours), 2000, replace=False))
    x = np.array([0.31, 1.0, 2.7, 4.0, 13.9])
    V = ours.values(x, which)
    for row, k in zip(V, which):
        theirs = np.array(evaluate(ours.name(k), x))
        fine = np.isfinite(theirs) & np.isfinite(row)
        assert np.allclose(row[fine], theirs[fine], rtol=1e-9), ours.name(k)
        # Python makes (-2) ** 0.5 a complex number and 0 ** -1 an error; numpy says nan and inf.
        assert not np.any(np.isfinite(theirs) & ~np.isfinite(row)), ours.name(k)
    assert np.array_equal(V, ours.values(x)[which], equal_nan=True)


def test_length_is_the_count_of_numbers_and_x():
    ours = formulas()
    for k in np.random.default_rng(2).choice(len(ours), 2000, replace=False):
        assert sum(c.isdigit() or c == "x" for c in ours.name(k)) == ours.length_of[k]
    assert np.all(np.diff(ours.length_of) >= 0)
    assert ours.per_length.sum() == len(ours) == len(ours.length_of)
    assert ours.per_length.tolist() == np.bincount(ours.length_of)[1:].tolist()


def test_no_two_shapes_are_the_same():
    """At new places: no two are proportional and have values at the same places."""
    ours = formulas(4)
    V = ours.values([1.07, 1.31, 1.52, 1.77, 1.93, 2.13])
    with np.errstate(all="ignore"):
        # beyond 1e6 a "1 + ..." in front is lost in the comparison
        fine = np.all((np.abs(V) < 1e6) & (np.abs(V) > 1e-6), axis=1)
        logs = np.log(np.abs(V[fine]))
        turned = np.sign(V[fine]) * np.sign(V[fine][:, :1])
    rows = np.round(np.concatenate([logs - logs[:, :1], turned], axis=1), 7)
    # ((3 - x) ^ x) ^ 2 ends at x = 3, but ((3 - x) ^ 2) ^ x goes on
    ends = np.isfinite(ours.values([0.45, 3.3, 5.7]))[fine]
    assert len(rows) > 5000
    assert len(rows) - len(np.unique(rows, axis=0)) == 11
    # Five pairs like ((3 - x) ^ x) ^ 3 and ((3 - x) ^ 3) ^ x are the same for every real x. The
    # slightly complex test places tell them apart, so they are in the list twice.
    assert len(rows) - len(np.unique(np.concatenate([rows, ends], axis=1), axis=0)) == 5


def test_the_plain_name_is_kept():
    ours = formulas()
    names = {ours.name(k) for k in range(ours.per_length[:3].sum())}
    assert {"x", "1", "x * x", "1 / x", "x ^ (3 / 2)", "1 / (x * x)", "x ^ (1 / 2)"} <= names
    assert "2 * x" not in names  # only the unit differs from x


def test_formulas_without_a_value_at_some_places_are_in_the_list():
    ours = formulas(4)
    names = {ours.name(k) for k in range(len(ours))}
    assert "(x - 4) ^ (1 / 2)" in names
    assert "(1 - x) ^ x" in names


def test_other_settings():
    few = Formulas(3, numbers=(1, 2), signs="+*")
    assert few.tried > few.different > len(few) > 0
    assert all(set(few.name(k)) <= set("x12 +*()") for k in range(len(few)))
    assert formulas(3) is formulas(3)
    assert Formulas(1).per_length.tolist() == [2]
    assert Formulas(2).per_length.tolist() == [2, 16]


@pytest.mark.parametrize("wrong", [{"length": 0}, {"numbers": ()}, {"signs": "+%"}])
def test_wrong_settings(wrong):
    with pytest.raises(ValueError):
        Formulas(**wrong)


def test_each_pair_is_tried_once():
    """Length 2: 15 pairs of 5 leaves for + and *, 15 both ways for - / ^; the diagonal twice."""
    pairs = len(list(combinations_with_replacement(range(5), 2)))
    assert Formulas(2).tried == 5 + pairs * (2 + 2 * 3)
