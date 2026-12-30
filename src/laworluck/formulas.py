"""The list of all short formulas: every different one once, and one for each shape.

A formula is built from x and a few whole numbers with the signs + - * / ^. Its length is the
number of x's and numbers in it: x ^ (3 / 2) has length 3. Two formulas have the same shape if
they differ only by a factor, like x * x and 3 * (x * x): the factor is the unit, and that is free.

How are two formulas compared? Both are worked out at eight fixed test places. If the values agree
there to eight digits, they are the same. The places lie a little beside the real numbers, in the
complex plane, because every formula has a value there, also (x - 4) ^ (1 / 2).
"""

from functools import lru_cache

import numpy as np

SIGNS = "+-*/^"
TURNED = "-/^"  # for these, A sign B and B sign A are two formulas
X, NUMBER = -2, -1  # the kinds of a formula of length 1; all others are a place in SIGNS

_SIZES = [0.417022, 3.720324, 1.114375, 2.302333, 1.846756, 0.692339, 4.186260, 2.845561]
# All digits are needed: with round angles some values lie exactly on a border of the rounding
# below, and the same formula is taken for two.
_ANGLES = [
    0.3141592653589793,
    -0.4226182617406994,
    0.1736481776669303,
    0.5446390350150271,
    -0.224951054343865,
    0.484809620246337,
    -0.3583679495453002,
    0.0871557427476582,
]
PLACES = np.array(_SIZES) * np.exp(0.01j * np.array(_ANGLES))
DIGITS = 1e8  # compared are ln(size) and angle, in steps of 1 / DIGITS
LARGEST = 1e100  # a formula beyond this, or below 1 / LARGEST, at a test place is left out
BLOCK = 100_000  # so many formulas are worked out at a time


def apply(kind, a, b):
    """a sign b. A value that does not exist becomes nan or inf."""
    sign = SIGNS[kind]
    if sign == "+":
        return a + b
    if sign == "-":
        return a - b
    if sign == "*":
        return a * b
    return a / b if sign == "/" else np.power(a, b)


def _size_and_angle(values):
    """ln(size) and angle, side by side. An angle of -pi is the same as pi."""
    angle = np.angle(values)
    angle = np.where(angle < 1e-7 - np.pi, angle + 2 * np.pi, angle)
    return np.concatenate([np.log(np.abs(values)), angle], axis=1)


def _fingerprints(rows, shift):
    """One 64-bit number for each row of rounded values."""
    rounded = np.floor(rows * DIGITS + shift).astype(np.int64).view(np.uint64)
    h = np.full(len(rows), 0x9E3779B97F4A7C15, np.uint64)
    with np.errstate(over="ignore"):
        for column in rounded.T:
            h = (h ^ column) * np.uint64(0xBF58476D1CE4E5B9)
            h ^= h >> np.uint64(29)
            h *= np.uint64(0x94D049BB133111EB)
            h ^= h >> np.uint64(32)
    return h


class _Seen:
    """Which rows were met before? Rounded in two ways, one shifted by a half: two equal values
    that fall on both sides of a border in one way are safe in the other. No border lies at 0,
    where many values are."""

    def __init__(self):
        self.known = [np.empty(0, np.uint64), np.empty(0, np.uint64)]

    def new(self, rows):
        """True for every row that is met for the first time."""
        fresh = np.ones(len(rows), bool)
        for way, shift in enumerate((0.25, 0.75)):
            marks = _fingerprints(rows, shift)
            unique, first, which = np.unique(marks, return_index=True, return_inverse=True)
            known = self.known[way]
            old = np.isin(unique, known, assume_unique=True)
            fresh &= ~old[which] & (first[which] == np.arange(len(marks)))
            self.known[way] = np.sort(np.concatenate([known, unique[~old]]))
        return fresh


class Formulas:
    """All formulas up to `length`.

    tried       how many formulas were built and looked at
    different   how many of them are different
    length_of   the length of each shape
    per_length  how many shapes there are of length 1, 2, ...
    """

    def __init__(self, length=5, numbers=(1, 2, 3, 4), signs=SIGNS):
        if length < 1 or not numbers or not set(signs) <= set(SIGNS):
            raise ValueError("a length of at least 1, some numbers, and signs from + - * / ^")
        self.length, self.numbers, self.signs = length, tuple(numbers), signs
        self.tried = self.different = 0
        self._seen, self._seen_shapes = _Seen(), _Seen()
        self._start = [0]  # where the formulas of each length begin
        kept, values = [], []
        for n in range(1, length + 1):
            blocks = self._leaves() if n == 1 else self._pairs(n, values)
            parts, found = [], []
            for kind, left, right, V in blocks:
                part, V = self._keep(kind, left, right, V, last=n == length)
                parts.append(part)
                found.append(V)
            kept.append([np.concatenate(column) for column in zip(*parts)])
            values.append(np.concatenate(found))
            self._start.append(self._start[-1] + len(values[-1]))
        del self._seen, self._seen_shapes  # tens of megabytes, not needed any more
        kind, left, right, shape = (np.concatenate(column) for column in zip(*kept))
        self._kind, self._left, self._right = kind, left, right
        self._shapes = np.flatnonzero(shape)
        self.length_of = np.searchsorted(self._start, self._shapes, side="right")
        self.per_length = np.bincount(self.length_of, minlength=length + 1)[1:]

    def __len__(self):
        """The number of shapes."""
        return len(self._shapes)

    def _leaves(self):
        """The numbers first, then x: so 1 / (x * x) gets this name, not x / (x ^ 3)."""
        count = len(self.numbers)
        V = np.array([np.full(len(PLACES), complex(c)) for c in self.numbers] + [PLACES])
        kind = np.array([NUMBER] * count + [X], np.int8)
        yield kind, np.array([*self.numbers, 0], np.int32), np.zeros(count + 1, np.int32), V

    def _pairs(self, n, values):
        """All A sign B with together n numbers and x's, in blocks."""
        for a in range(1, n // 2 + 1):
            A, B = values[a - 1], values[n - a - 1]
            for sign in self.signs:
                kind = SIGNS.index(sign)
                for turned in (False, True)[: 1 + (sign in TURNED)]:
                    for first in range(0, len(A) * len(B), BLOCK):
                        k = np.arange(first, min(first + BLOCK, len(A) * len(B)))
                        i, j = k // len(B), k % len(B)
                        if 2 * a == n:  # both parts from the same list: each pair once
                            i, j = i[i <= j], j[i <= j]
                        P, Q = A[i], B[j]
                        i, j = i + self._start[a - 1], j + self._start[n - a - 1]
                        if turned:
                            P, Q, i, j = Q, P, j, i
                        with np.errstate(all="ignore"):
                            V = apply(kind, P, Q)
                        yield np.full(len(i), kind, np.int8), i, j, V

    def _keep(self, kind, left, right, V, last):
        """The new formulas of a block. Of the last length nothing is built, so there only one
        formula for each shape is kept, and no values."""
        self.tried += len(V)
        with np.errstate(all="ignore"):
            size = np.abs(V)
            rows = np.flatnonzero(np.all((size < LARGEST) & (size > 1 / LARGEST), axis=1))
        fresh = self._seen.new(_size_and_angle(V[rows]))
        rows = rows[fresh]
        self.different += len(rows)
        V = V[rows]
        shape = self._seen_shapes.new(_size_and_angle(V / V[:, :1]))
        if last:
            rows, V, shape = rows[shape], V[shape, :0], shape[shape]
        left, right = left[rows].astype(np.int32), right[rows].astype(np.int32)
        return (kind[rows], left, right, shape), V

    def values(self, x, which=None):
        """The value of every shape (or only of `which`) at every x, with real numbers.

        Shapes x places; nan or inf where a formula has no value.
        """
        x = np.atleast_1d(np.asarray(x, float))
        wanted = self._shapes if which is None else self._shapes[which]
        shorter = self._start[-2]  # the formulas that others are built from
        V = np.empty((shorter, len(x)))
        with np.errstate(all="ignore"):
            for start, end in zip(self._start[:-2], self._start[1:-1]):
                V[start:end] = self._work_out(np.arange(start, end), V, x)
            out = np.empty((len(wanted), len(x)))
            for start in range(0, len(wanted), BLOCK):
                rows = wanted[start : start + BLOCK]
                part = out[start : start + BLOCK]
                long = rows >= shorter
                part[~long] = V[rows[~long]]
                part[long] = self._work_out(rows[long], V, x)
        return out

    def _work_out(self, rows, V, x):
        out = np.empty((len(rows), len(x)))
        kind, left, right = self._kind[rows], self._left[rows], self._right[rows]
        for k in np.unique(kind):
            here = np.flatnonzero(kind == k)
            if k == X:
                out[here] = x
            elif k == NUMBER:
                out[here] = left[here][:, None]
            else:
                out[here] = apply(k, V[left[here]], V[right[here]])
        return out

    def name(self, shape):
        """The formula as text, for example x ^ (3 / 2)."""
        return self._name(self._shapes[shape], outer=True)

    def _name(self, k, outer=False):
        kind, left, right = self._kind[k], self._left[k], self._right[k]
        if kind == X:
            return "x"
        if kind == NUMBER:
            return str(left)
        text = f"{self._name(left)} {SIGNS[kind]} {self._name(right)}"
        return text if outer else f"({text})"


@lru_cache(maxsize=2)
def formulas(length=5, numbers=(1, 2, 3, 4), signs=SIGNS):
    """The list for these settings, made only once."""
    return Formulas(length, numbers, signs)
