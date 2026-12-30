"""How many numbers, and how exact, until a true law is found? The truth is a random formula of a
known length, every shape of that length equally likely."""

import numpy as np

import common
from laworluck.race import LAW, Race

NAME = "need"
FILES = {
    "need.csv": ("length", "n", "noise", "seed", "truth", "verdict", "share", "right", "rank"),
}
LENGTHS = (2, 3, 4, 5)
COUNTS = (3, 4, 5, 6, 8, 12, 20)
NOISES = (0.0001, 0.001, 0.003, 0.01, 0.03)
SEEDS = 40


def jobs(quick):
    counts = COUNTS[1:2] if quick else COUNTS
    return [(n, seed) for n in counts for seed in common.seeds(SEEDS, quick)]


def run(n, seed, quick):
    rows = []
    rng = np.random.default_rng([seed, n])
    race = Race(common.places(rng, n))
    length_of = race.formulas.length_of[race.rows]
    for length in LENGTHS:
        for noise in NOISES:
            truth = rng.choice(np.flatnonzero(length_of == length))  # a row of the race
            verdict = race.judge(race.logs[truth] + noise * rng.normal(size=n), logs=True)
            rank = 1 + int(np.sum(verdict.shares > verdict.shares[truth]))
            right = int(verdict.order[0] == truth)
            name = race.formulas.name(race.rows[truth])
            row = (length, n, noise, seed, name, verdict.verdict, verdict.share, right, rank)
            rows.append(row)
    return {"need.csv": rows}


def found(row):
    """It says "law", and it means the right one."""
    return row["verdict"] == LAW and row["right"] == 1
