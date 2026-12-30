"""The museum: what the program says after the first 3, 4, ... numbers, and what came later."""

import numpy as np

import common
from laworluck.museum import BY_KEY, MUSEUM
from laworluck.race import Race
from laworluck.rivals import NAMES

NAME = "museum"
RIVALS = tuple(name.removeprefix("any ").replace(" ", "_") for name in NAMES)
FILES = {
    "museum.csv": (
        *("exhibit", "known", "verdict", "share", "formula", "unit", "error"),
        *RIVALS,
        *("law_share", "fits"),
    ),
    "museum_later.csv": (
        *("exhibit", "x", "year", "who", "low", "middle", "high", "true", "inside"),
    ),
}
AS_WELL = 2  # a formula fits "as well" if its sum of squares is at most twice the best one


def jobs(quick):
    keys = ("coulomb", "balmer") if quick else [exhibit.key for exhibit in MUSEUM]
    return [(key, 0) for key in keys]


def law_values(law, x):
    """The law that is held to be right today, at x. It is text in museum.py, so nothing foreign."""
    return eval(law.replace("^", "**"), {"__builtins__": {}}, {"x": np.asarray(x, float)})


def run(key, seed, quick):
    exhibit = BY_KEY[key]
    rows = []
    for known in range(3, len(exhibit.x) + 1):
        race = Race(exhibit.x[:known])
        verdict = race.judge(exhibit.y[:known])
        best = verdict.top(1)[0]
        law_share = None
        if exhibit.law:
            law = common.shape_of(race, np.log(law_values(exhibit.law, race.x)))
            law_share = float(verdict.shares[law])
        fits = int(np.sum(verdict.S <= AS_WELL * verdict.S.min()))
        row = (key, known, verdict.verdict, best.share, best.name, f"{best.unit:.6g}", best.error)
        rows.append((*row, *map(float, verdict.rivals), law_share, fits))
    later = []
    if exhibit.later:
        f = verdict.forecast([one.x for one in exhibit.later])
        for one, low, middle, high in zip(exhibit.later, *f[:3]):
            hit = int(low <= one.y <= high)
            later.append((key, one.x, one.year, one.who, *map(float, (low, middle, high)), one.y))
            later[-1] += (hit,)
    return {"museum.csv": rows, "museum_later.csv": later}
