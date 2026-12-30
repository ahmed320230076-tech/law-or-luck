"""The race: every short formula and five kinds of curves with a free number, and their shares.

Share of a candidate = its chance beforehand * how well it explains the numbers, all together 1.
Beforehand, half of the chance goes to the formulas (every length the same, within a length every
shape the same) and half to the rivals. How well: S ^ (-(n - 1) / 2), where S is the sum of the
squared errors of ln|y| after the best unit, and n the number of numbers. This is what remains when
the unit and the size of the errors are unknown and averaged over; see rivals.py.
(In a textbook: posterior = prior * marginal likelihood.)
"""

from collections import namedtuple
from functools import cached_property
from math import exp, log

import numpy as np
from scipy.special import stdtr

from .formulas import formulas as all_formulas
from .rivals import LEAST, SMALLEST, rivals

SURE = 0.9  # a verdict needs this share
LAW, NO_FORMULA, UNDECIDED = "law", "no short formula", "undecided"
MOST_NUMBERS = 100  # memory: 200,000 formulas at each x
ONE_BY_ONE, SAMPLE = 400, 1200  # formulas in a forecast; see Verdict._some

Row = namedtuple("Row", "share name unit error")
Forecast = namedtuple("Forecast", "low middle high without")


class Problem(Exception):
    """Something is wrong with the numbers. The message is meant for the user."""


def _checked_x(x):
    x = np.asarray(x, float)
    if x.ndim != 1 or len(x) < 3:
        raise Problem("at least three numbers are needed")
    if len(x) > MOST_NUMBERS:
        raise Problem(f"at most {MOST_NUMBERS} numbers are possible")
    if not np.all(np.isfinite(x) & (x > 0)):
        raise Problem("every x must be greater than 0")
    if np.ptp(x) == 0:
        raise Problem("all x are the same")
    return x


class Race:
    """Everything that depends on the x only. Judging one set of y is then quick."""

    def __init__(self, x, formulas=None, half=0.5, without=()):
        """`half`: the chance of the formulas beforehand; `without`: names of rivals to leave out"""
        self.x, self.n = _checked_x(x), len(x)
        self.formulas = formulas or all_formulas()
        self.rivals = [rival for rival in rivals(self.x) if rival.name not in without]
        V = self.formulas.values(self.x)
        with np.errstate(all="ignore"):
            good = np.all(np.isfinite(V) & (V != 0), axis=1)
            good &= np.all((V > 0) == (V[:, :1] > 0), axis=1)  # y has one sign, so must they
            self.rows = np.flatnonzero(good)  # the shapes that are in the race
            V = V[good]
            self.positive = V[:, 0] > 0
            logs = np.log(np.abs(V, out=V), out=V)
        self.middle = logs.mean(axis=1)
        logs -= self.middle[:, None]
        self.logs = logs
        length = self.formulas.length_of[self.rows]
        in_length = self.formulas.per_length[length - 1]
        self.chance = np.log(half / self.formulas.length / in_length)
        self.rival_chance = log((1 - half) / len(self.rivals))

    def judge(self, y, logs=False):
        """The verdict on the numbers y, one for each x (with logs=True: on ln|y|)."""
        return Verdict(self, y, logs)


class Verdict:
    """shares: of the formulas in the race; rivals: of the rivals; together 1."""

    def __init__(self, race, y, logs=False):
        y = np.asarray(y, float)
        if y.shape != (race.n,):
            raise Problem(f"{race.n} x, but {y.size} y")
        if not np.all(np.isfinite(y)) or (not logs and not np.all(y > 0) and not np.all(y < 0)):
            raise Problem("every y must be greater than 0, or every y less than 0")
        self.race, self.sign = race, 1 if logs else np.sign(y[0])
        z = y if logs else np.log(np.abs(y))
        self.centre = float(z.mean())
        self.z = z - self.centre
        errors = race.logs - self.z
        self.S = np.maximum(np.einsum("ij,ij->i", errors, errors), SMALLEST)
        short = race.chance - (race.n - 1) / 2 * np.log(self.S)
        free = np.array([rival.weight(self.z) for rival in race.rivals]) + race.rival_chance
        top = max(short.max(), free.max())
        short, free = np.exp(short - top), np.exp(free - top)
        total = short.sum() + free.sum()
        self.shares, self.rivals = short / total, free / total

    @cached_property
    def order(self):
        """The formulas in the race, the likeliest first."""
        return np.argsort(-self.shares, kind="stable")

    @property
    def share(self):
        """Of the likeliest formula."""
        return float(self.shares[self.order[0]])

    @property
    def verdict(self):
        if self.share >= SURE:
            return LAW
        return NO_FORMULA if self.rivals.sum() >= SURE else UNDECIDED

    def top(self, many):
        """The likeliest formulas: (share, name, unit, error). y = unit * formula; the error is
        relative, 0.01 for a typical distance of 1%."""
        return [self.row(k) for k in self.order[:many]]

    def row(self, k):
        race = self.race
        unit = self.sign * (1 if race.positive[k] else -1) * exp(self.centre - race.middle[k])
        error = float(np.sqrt(self.S[k] / (race.n - 1)))
        return Row(float(self.shares[k]), race.formulas.name(race.rows[k]), unit, error)

    def _some(self):
        """The 400 likeliest formulas with their shares. For the many others stands an even sample
        of them, in which each has the same share."""
        first, rest = self.order[:ONE_BY_ONE], self.order[ONE_BY_ONE:]
        total = np.cumsum(self.shares[rest])
        if not len(rest) or total[-1] < 1e-6:
            return first, self.shares[first]
        at = np.searchsorted(total, (np.arange(SAMPLE) + 0.5) / SAMPLE * total[-1])
        shares = np.full(SAMPLE, total[-1] / SAMPLE)
        return np.concatenate([first, rest[at]]), np.concatenate([self.shares[first], shares])

    def _candidates(self, new):
        """Everything as t distributions of ln|y| at the new x: (weights, middles, widths)."""
        race = self.race
        which, share = self._some()
        with np.errstate(all="ignore"):
            V = race.formulas.values(new, race.rows[which])
            # A formula that changes its sign has no value there: the numbers have one sign.
            V = np.where((V > 0) == race.positive[which][:, None], np.abs(V), np.nan)
            places = np.log(V) - race.middle[which][:, None]
        width = np.sqrt(self.S[which] / (race.n - 1) * (1 + 1 / race.n))
        parts = [(share, places, np.repeat(width[:, None], len(new), axis=1))]
        for share, rival in zip(self.rivals, race.rivals):
            if share > LEAST:
                w, places, widths = rival.forecast(self.z, new)
                parts.append((share * w, places, widths))
        weights, places, widths = (np.concatenate(column) for column in zip(*parts))
        total = weights.sum()
        keep = weights > LEAST / 10
        weights, places, widths = weights[keep], places[keep], widths[keep]
        here = np.isfinite(places)
        weights = np.where(here, weights[:, None], 0)
        left = weights.sum(axis=0)
        if np.any(left == 0):
            raise Problem("no candidate has a value at one of the new x")
        places = np.where(here, places, 0) + self.centre
        return weights / left, places, widths, np.maximum(1 - left / total, 0)

    def _new(self, new):
        new = np.atleast_1d(np.asarray(new, float))
        if not np.all(np.isfinite(new) & (new > 0)):
            raise Problem("every x must be greater than 0")
        return new

    def forecast(self, new, chances=(0.05, 0.5, 0.95)):
        """The next measured y at the new x: low, middle and high end of the 90% range, and the
        share of the candidates that have no value there (they are left out)."""
        weights, places, widths, without = self._candidates(self._new(new))
        ends = [self._point(weights, places, widths, chance) for chance in chances]
        ends = [self.sign * np.exp(np.minimum(end, 700)) for end in ends]
        if self.sign < 0:
            ends.reverse()
        return Forecast(*ends, without)

    def _point(self, weights, places, widths, chance):
        """Where the mixture reaches this chance, by halving."""
        reach = 60 * widths.max(axis=0)
        low, high = places.min(axis=0) - reach, places.max(axis=0) + reach
        for _ in range(45):
            middle = (low + high) / 2
            below = (weights * stdtr(self.race.n - 1, (middle - places) / widths)).sum(axis=0)
            low, high = (
                np.where(below < chance, middle, low),
                np.where(below < chance, high, middle),
            )
        return (low + high) / 2

    def below(self, new, y, logs=False):
        """The chance that the next measured |y| at each new x is below |y|."""
        weights, places, widths, _ = self._candidates(self._new(new))
        z = np.atleast_1d(np.asarray(y, float))
        z = z if logs else np.log(np.abs(z))
        return (weights * stdtr(self.race.n - 1, (z - places) / widths)).sum(axis=0)
