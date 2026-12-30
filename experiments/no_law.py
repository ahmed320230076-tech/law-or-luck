"""Truths that are no short formula: how often does the program call one a law?

The first four belong to the rivals (a curve with a free number). The other five are in no list of
the program at all.
"""

import numpy as np

import common
from laworluck.race import Race

NAME = "no_law"
FILES = {
    "no_law.csv": (
        *("truth", "n", "noise", "seed", "verdict", "share", "formula", "rivals"),
        *common.WHERE,
    )
}
COUNTS = (6, 12, 20)
NOISES = (0.001, 0.01, 0.05)
SEEDS = 60


def a_power(rng, x):
    return x ** rng.uniform(0.5, 3)


def a_line(rng, x):
    return rng.uniform(0.2, 5) + rng.uniform(0.2, 5) * x


def growth(rng, x):
    return np.exp(rng.uniform(0.1, 0.6) * x)


def a_hyperbola(rng, x):
    return 1 / (rng.uniform(0.2, 5) + rng.uniform(0.2, 5) * x)


def a_wave(rng, x):
    return 3 + x + rng.uniform(0.5, 1.5) * np.sin(rng.uniform(1, 2) * x + rng.uniform(0, 6))


def an_s_shape(rng, x):
    return 1 / (1 + np.exp((rng.uniform(4, 7) - x) / rng.uniform(0.6, 1.5)))


def a_bell(rng, x):
    return np.exp(-(((x - rng.uniform(3, 7)) / rng.uniform(2, 4)) ** 2) / 2)


def two_decays(rng, x):
    return np.exp(-rng.uniform(0.6, 1.5) * x) + rng.uniform(0.05, 0.3) * np.exp(
        -rng.uniform(0.05, 0.2) * x
    )


def a_random_walk(rng, x):
    """ln y takes a random step from each x to the next larger one."""
    order = np.argsort(x)
    steps = rng.normal(size=len(x)) * np.sqrt(np.diff(np.log(x[order]), prepend=0))
    out = np.empty(len(x))
    out[order] = np.exp(np.cumsum(steps))
    return out


TRUTHS = {
    "any power": a_power,
    "any line": a_line,
    "any growth": growth,
    "any hyperbola": a_hyperbola,
    "wave on a line": a_wave,
    "S-shape": an_s_shape,
    "bell": a_bell,
    "two decays": two_decays,
    "random walk": a_random_walk,
}
IN_THE_RACE = tuple(TRUTHS)[:4]


def jobs(quick):
    counts = COUNTS[:1] if quick else COUNTS
    return [(n, seed) for n in counts for seed in common.seeds(SEEDS, quick)]


def run(n, seed, quick):
    rows = []
    rng = np.random.default_rng([seed, n])
    x = common.places(rng, n)
    race, new = Race(x), common.later_places(rng, x)
    everywhere = np.concatenate([x, new])
    for truth, make in TRUTHS.items():
        for noise in NOISES:
            z = np.log(make(rng, everywhere)) + noise * rng.normal(size=n + len(new))
            verdict = race.judge(z[:n], logs=True)
            best = verdict.top(1)[0]
            row = (truth, n, noise, seed, verdict.verdict, best.share, best.name)
            hits = common.inside(verdict, new, z[n:])
            rows.append((*row, float(verdict.rivals.sum()), *hits))
    return {"no_law.csv": rows}
