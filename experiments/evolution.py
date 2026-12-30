"""The notebook's method against trying every formula.

On the notebook's own task: how often does evolution find the formula? And on two tables of the
museum: how many different winners do 100 runs give, and what share have they in the race?
"""

import time

import numpy as np

import common
from laworluck.evolution import NOTEBOOK_SIGNS, evolve, notebook, notebook_task, values
from laworluck.formulas import Formulas
from laworluck.museum import BY_KEY
from laworluck.race import Race

NAME = "evolution"
FILES = {
    "evolution.csv": ("method", "seed", "found", "error", "seconds", "looked_at", "formula"),
    "evolution_museum.csv": ("exhibit", "seed", "formula", "error", "share", "rank"),
}
EXACT = 1e-12  # the mean squared error of the right formula is rounding only
EXHIBITS = ("kepler", "titius")
SEEDS = 100


def jobs(quick):
    return [
        ("all", 0),
        *((kind, seed) for kind in ("notebook", *EXHIBITS) for seed in common.seeds(SEEDS, quick)),
    ]


def try_all():
    """Every formula with the notebook's four signs and up to five numbers and x's. The numbers
    -1, -2, -3 of the notebook are not needed: there is a minus sign."""
    x, y = notebook_task()
    start = time.perf_counter()
    ours = Formulas(5, (1, 2, 3), NOTEBOOK_SIGNS.signs)
    with np.errstate(all="ignore"):
        V = ours.values(x)
        unit = (V @ y) / np.einsum("ij,ij->i", V, V)  # the list has one formula for each shape
        error = ((unit[:, None] * V - y) ** 2).mean(axis=1)
    best = int(np.nanargmin(error))
    seconds = time.perf_counter() - start
    row = ("all", 0, int(error[best] < EXACT), f"{error[best]:.3e}", seconds, ours.tried)
    return (*row, ours.name(best))


def run(kind, seed, quick):
    out = {file: [] for file in FILES}
    if kind == "all":
        out["evolution.csv"].append(try_all())
    elif kind == "notebook":
        start = time.perf_counter()
        winner = notebook(seed)
        seconds = time.perf_counter() - start
        row = (kind, seed, int(winner.error < EXACT), f"{winner.error:.3e}", seconds)
        out["evolution.csv"].append((*row, winner.looked_at, winner.formula))
    else:
        exhibit = BY_KEY[kind]
        winner = evolve(exhibit.x, exhibit.y, seed)
        race = _race(kind)
        verdict = race.judge(exhibit.y)
        k = common.shape_of(race, common.ln(values(winner.tree, race.x)))
        share = None if k is None else float(verdict.shares[k])
        rank = None if k is None else 1 + int(np.sum(verdict.shares > share))
        error = (winner.error * race.n / (race.n - 1)) ** 0.5  # as the race counts it
        out["evolution_museum.csv"].append((kind, seed, winner.formula, error, share, rank))
    return out


_races = {}


def _race(kind):
    if kind not in _races:
        _races[kind] = Race(BY_KEY[kind].x)
    return _races[kind]
