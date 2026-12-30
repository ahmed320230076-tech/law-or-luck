"""What several experiments need: seeds, places for the numbers, and the race at these places."""

import numpy as np

FIRST_SEED = 1000  # the rules of the program were made on smaller seeds
FARTHEST = 10.0  # the numbers lie at x from 1 to 10
FAR = (1.5, 3.0)  # later numbers: inside the range, and at so many times the largest x
WHERE = ("inside", "near", "far")  # the names of these three places


def seeds(count, quick):
    return range(FIRST_SEED, FIRST_SEED + (2 if quick else count))


def three_digits(x):
    return np.array([float(f"{value:.3g}") for value in np.atleast_1d(x)])


def places(rng, n):
    """n places that look like those of a real table: even in ln x, three digits, all different."""
    while True:
        x = np.sort(three_digits(np.exp(rng.uniform(0, np.log(FARTHEST), n))))
        if len(np.unique(x)) == n:
            return x


def later_places(rng, x):
    """One place inside the range of x and two beyond it."""
    return np.array([rng.uniform(x[0], x[-1]), *(times * x[-1] for times in FAR)])


def inside(verdict, new, z):
    """Is ln|y| of each later number in the 90% range? None where the truth has no value."""
    known = np.isfinite(z)
    out = [None] * len(z)
    if known.any():
        chance = verdict.below(new[known], z[known], logs=True)
        for k, c in zip(np.flatnonzero(known), chance):
            out[k] = int(0.05 <= c <= 0.95)
    return out


def ln(values):
    """ln|y|, nan where there is no value; and whether the numbers all have one sign."""
    with np.errstate(all="ignore"):
        logs = np.log(np.abs(values))
    return np.where(np.isfinite(logs), logs, np.nan)


def shape_of(race, logs):
    """The place in the race of the formula with these ln|y| (any unit), or None."""
    distance = np.abs(race.logs - (logs - logs.mean())).max(axis=1)
    best = int(np.argmin(distance))
    return best if distance[best] < 1e-9 else None
