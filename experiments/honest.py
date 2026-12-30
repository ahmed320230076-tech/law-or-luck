"""Are the shares honest? Truths are drawn exactly as the program assumes them: of all cases in
which it says "95%", it should then be right in 95%. And 90% of the later numbers should lie in the
90% range. This tests the program, not the world: no_law.py has truths that it does not expect."""

import numpy as np

import common
from laworluck.race import Race
from laworluck.rivals import CHANGE, LENGTHS, SIZES, STEEPEST

NAME = "honest"
FILES = {
    "honest.csv": (
        *("n", "noise", "seed", "kind", "truth", "verdict", "share", "formula", "right"),
        *("rivals", *common.WHERE),
    )
}
COUNTS = (4, 6, 10, 20)
NOISES = (0.001, 0.01, 0.05)
SEEDS = 200


def jobs(quick):
    counts = COUNTS[:1] if quick else COUNTS
    return [(n, seed) for n in counts for seed in common.seeds(SEEDS, quick)]


def draw_smooth(rng, rival, x, new, noise):
    """A Gaussian process at x and at the new places."""
    kind = rng.integers(len(rival.kinds))
    size = rng.choice(SIZES)
    scale = np.log if kind >= len(LENGTHS) else np.asarray
    t = scale(np.concatenate([x, new])) / np.ptp(scale(x))
    gap = (t[:, None] - t) / LENGTHS[kind % len(LENGTHS)]
    values, vectors = np.linalg.eigh(np.exp(-(gap**2) / 2))
    return noise * size * (vectors @ (np.sqrt(np.maximum(values, 0)) * rng.normal(size=len(t))))


def draw(rng, race, new, noise):
    """(kind, name, ln y at x and at the new places) of a truth that has a value at every x."""
    everywhere = np.concatenate([race.x, new])
    while True:
        if rng.random() < 0.5:
            length = rng.integers(1, race.formulas.length + 1)
            shape = rng.choice(np.flatnonzero(race.formulas.length_of == length))
            if shape not in race.rows:
                continue
            values = race.formulas.values(everywhere, [shape])[0]
            values[(values > 0) != (values[0] > 0)] = np.nan
            return "formula", race.formulas.name(shape), common.ln(values)
        rival = race.rivals[rng.integers(len(race.rivals))]
        if rival.name == "any smooth curve":
            return rival.name, "", draw_smooth(rng, rival, race.x, new, noise)
        most = STEEPEST if rival.name == "any power" else CHANGE
        g = rng.uniform(-most, most)
        logs = rival.curve(np.array([[g]]), everywhere)[0]
        if np.all(np.isfinite(logs[: race.n])):
            return rival.name, f"{g:.3f}", logs


def run(n, seed, quick):
    rows = []
    rng = np.random.default_rng([seed, n])
    x = common.places(rng, n)
    race, new = Race(x), common.later_places(rng, x)
    for noise in NOISES:
        kind, truth, logs = draw(rng, race, new, noise)
        z = logs + noise * rng.normal(size=len(logs))
        verdict = race.judge(z[:n], logs=True)
        # Not verdict.top: these y can be too large for a computer. Their ln is not.
        name = race.formulas.name(race.rows[verdict.order[0]])
        right = int(kind == "formula" and name == truth)
        row = (n, noise, seed, kind, truth, verdict.verdict, verdict.share, name, right)
        rows.append((*row, float(verdict.rivals.sum()), *common.inside(verdict, new, z[n:])))
    return {"honest.csv": rows}
