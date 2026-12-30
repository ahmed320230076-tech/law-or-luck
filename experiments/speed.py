"""Time: the list of formulas for each length, a new set of x, and a new set of y. Runs alone."""

import time

from laworluck.formulas import Formulas
from laworluck.museum import KEPLER
from laworluck.race import Race

NAME = "speed"
FILES = {
    "speed.csv": (
        *("length", "repeat", "tried", "different", "shapes"),
        *("seconds_list", "seconds_x", "seconds_y"),
    ),
}


def jobs(quick):
    return [(length, repeat) for length in range(1, 4 if quick else 6) for repeat in range(3)]


def run(length, repeat, quick):
    clock = [time.perf_counter()]
    ours = Formulas(length)
    clock.append(time.perf_counter())
    race = Race(KEPLER.x, ours)
    clock.append(time.perf_counter())
    race.judge(KEPLER.y).top(1)
    clock.append(time.perf_counter())
    seconds = [b - a for a, b in zip(clock, clock[1:])]
    row = (length, repeat, ours.tried, ours.different, len(ours), *seconds)
    return {"speed.csv": [row]}
