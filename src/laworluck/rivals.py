"""The rivals of the short formulas: five kinds of curves with a free number.

If the numbers follow x ^ 1.7031, some short formula always comes close. So "any power" must be in
the race, too. A rival is not judged by its best free number but by the average over all of them:
a curve that can be bent to fit anything pays for it.

Everything here works with z = ln|y| minus its mean. The unit of y and the size of the errors are
not known. Both are averaged over (integrated out, with the usual priors 1/unit and 1/error), and
what remains of a curve is S ^ (-(n - 1) / 2), where S is its sum of squared errors. A forecast is
a mixture of t distributions with n - 1 degrees of freedom: (weights, middles, widths).
"""

from math import log

import numpy as np

SMALLEST = 1e-13  # no sum of squares is smaller: numbers in a computer have 16 digits
STEEPEST = 6.0  # powers from x^-6 to x^6
CHANGE = log(1000)  # the other curves change by a factor of up to 1,000 over the data ...
FARTHEST = 600.0  # ... or by more, if y itself does; beyond e^600 a computer cannot count
LENGTHS = (0.1, 0.2, 0.4, 0.8, 1.6, 3.2)  # of the smooth curve, as a part of the range of x
SIZES = 10.0 ** np.arange(0, 6.5, 0.5)  # of the smooth curve, against the errors
LEAST = 1e-7  # parts of a forecast with a smaller weight are left out


def log_mean(logs):
    top = np.max(logs)
    return top + log(np.mean(np.exp(logs - top)))


def _line(g, s):
    """ln of the straight line that is 1 at s = 0 and e^g at s = 1; nan where it is not positive.

    Counted from the end with the smaller value, else a steep line loses all its digits.
    """
    with np.errstate(all="ignore"):
        rising = np.log1p(np.expm1(np.maximum(g, 0)) * s)
        falling = g + np.log1p(np.expm1(np.maximum(-g, 0)) * (1 - s))
        value = np.where(g >= 0, rising, falling)
    return np.where(np.isfinite(value), value, np.nan)


class OneNumber:
    """A family of curves with one free number g from -most to most, every g equally likely.

    curve(g, x) gives ln y for a column of g's and a row of x's, without the unit.
    """

    def __init__(self, name, x, curve, most=None):
        self.name, self.x, self.curve = name, x, curve
        self._most = most

    def most(self, z):
        return self._most or min(max(CHANGE, 2 * float(np.ptp(z))), FARTHEST)

    def _errors(self, g, z):
        """S for every g, and the mean of each curve."""
        C = self.curve(g[:, None], self.x)
        middle = C.mean(axis=1)
        return np.maximum(((C - middle[:, None] - z) ** 2).sum(axis=1), SMALLEST), middle

    def _places(self, z):
        """(g, S, mean of the curve, ln of the weight of each g). The weights are a sum in place
        of the integral over g: 801 even places, and 8 finer and finer grids around the best."""
        most, reach = self.most(z), 0.5
        g = np.linspace(-most, most, 801)
        for _ in range(8):
            best = g[np.argmin(self._errors(g, z)[0])]
            near = np.linspace(best - reach, best + reach, 161)
            g = np.unique(np.concatenate([g, np.clip(near, -most, most)]))
            reach /= 6
        S, middle = self._errors(g, z)
        width = np.zeros(len(g))
        width[1:] += np.diff(g) / 2
        width[:-1] += np.diff(g) / 2
        return g, S, middle, -(len(z) - 1) / 2 * np.log(S) + np.log(width / (2 * most))

    def weight(self, z):
        """ln of the mean of S ^ (-(n - 1) / 2) over all g."""
        logs = self._places(z)[3]
        return log_mean(logs) + log(len(logs))

    def best_number(self, z):
        g, S, _, _ = self._places(z)
        return float(g[np.argmin(S)])

    def forecast(self, z, new):
        g, S, middle, logs = self._places(z)
        w = np.exp(logs - logs.max())
        w /= w.sum()
        keep = w > LEAST
        places = self.curve(g[keep][:, None], new) - middle[keep][:, None]
        n = len(z)
        width = np.sqrt(S[keep] / (n - 1) * (1 + 1 / n))
        return w[keep] / w[keep].sum(), places, np.repeat(width[:, None], len(new), axis=1)


class Smooth:
    """Any smooth curve: a Gaussian process for ln y over x or over ln x.

    There are 156 of them (2 scales, 6 lengths, 13 sizes), all equally likely. The errors have
    size 1 here, the curve `size` times that; the constant and the true size are averaged over.
    """

    name = "any smooth curve"

    def __init__(self, x):
        self.x, self.n = x, len(x)
        self.kinds = []  # (turn x into the scale, length, eigenvectors)
        k = []
        for scale in (lambda v: v, np.log):
            t = scale(x)
            low, span = t.min(), np.ptp(t)
            for length in LENGTHS:

                def near(new, scale=scale, low=low, span=span, length=length):
                    """How alike the curve is at the x of the data and at the new x."""
                    gap = (scale(new) - scale(self.x)[:, None]) / span
                    return np.exp(-(gap**2) / (2 * length**2))

                values, vectors = np.linalg.eigh(near(x))
                self.kinds.append((near, vectors))
                k.append(1 + SIZES[:, None] ** 2 * np.maximum(values, 0))
        self.k = np.array(k)  # kinds x sizes x n
        self.ones = np.array([vectors.sum(axis=0) for _, vectors in self.kinds])
        self.middle = (self.ones[:, None] ** 2 / self.k).sum(axis=2)
        self.base = 0.5 * (log(self.n) - np.log(self.middle) - np.log(self.k).sum(axis=2))

    def _fits(self, z):
        """For every kind and size: ln of its weight, S, the constant; and z turned."""
        turned = np.array([z @ vectors for _, vectors in self.kinds])
        across = (self.ones[:, None] * turned[:, None] / self.k).sum(axis=2)
        S = (turned[:, None] ** 2 / self.k).sum(axis=2) - across**2 / self.middle
        S = np.maximum(S, SMALLEST)
        logs = self.base - (self.n - 1) / 2 * np.log(S)
        return logs, S, across / self.middle, turned

    def weight(self, z):
        return log_mean(self._fits(z)[0])

    def forecast(self, z, new):
        logs, S, constant, turned = self._fits(z)
        w = np.exp(logs - logs.max())
        w /= w.sum()
        kinds, sizes = np.nonzero(w > LEAST)
        places, widths = [], []
        for a, b in zip(kinds, sizes):
            near, vectors = self.kinds[a]
            pull = SIZES[b] ** 2 * vectors.T @ near(new)
            k, ones, c = self.k[a, b], self.ones[a], constant[a, b]
            places.append(c + pull.T @ ((turned[a] - c * ones) / k))
            spread = 1 + SIZES[b] ** 2 - (pull**2 / k[:, None]).sum(axis=0)
            spread += (1 - pull.T @ (ones / k)) ** 2 / self.middle[a, b]
            widths.append(np.sqrt(S[a, b] / (self.n - 1) * np.maximum(spread, 1)))
        w = w[kinds, sizes]
        return w / w.sum(), np.array(places), np.array(widths)


def rivals(x):
    """The five rivals for numbers at these x."""
    x = np.asarray(x, float)
    low, span = x.min(), np.ptp(x)

    def part(new):  # 0 at the smallest x, 1 at the largest
        return (new - low) / span

    return (
        OneNumber("any power", x, lambda g, new: g * np.log(new), STEEPEST),
        OneNumber("any growth", x, lambda g, new: g * part(new)),
        OneNumber("any line", x, lambda g, new: _line(g, part(new))),
        OneNumber("any hyperbola", x, lambda g, new: -_line(-g, part(new))),
        Smooth(x),
    )


NAMES = ("any power", "any growth", "any line", "any hyperbola", "any smooth curve")
