"""The museum with other choices: other signs, other numbers, shorter formulas, another chance
beforehand, one rival less. Which verdicts depend on a choice of mine?"""

from laworluck.formulas import Formulas, formulas
from laworluck.museum import MUSEUM
from laworluck.race import Race
from laworluck.rivals import NAMES

NAME = "signs"
FILES = {
    "signs.csv": ("change", "exhibit", "verdict", "share", "formula", "rivals"),
}
OURS = "as it is"
# {change: (settings of the list of formulas, settings of the race)}
CHANGES = {
    OURS: ({}, {}),
    "without ^": ({"signs": "+-*/"}, {}),
    "numbers 1 to 3": ({"numbers": (1, 2, 3)}, {}),
    "length up to 4": ({"length": 4}, {}),
    "length up to 4, numbers 1 to 9": ({"length": 4, "numbers": tuple(range(1, 10))}, {}),
    "20% for the formulas": ({}, {"half": 0.2}),
    "80% for the formulas": ({}, {"half": 0.8}),
    **{f"without {name}": ({}, {"without": (name,)}) for name in NAMES},
}


def jobs(quick):
    changes = (OURS, "length up to 4") if quick else CHANGES
    return [(change, 0) for change in changes]


def run(change, seed, quick):
    of_list, of_race = CHANGES[change]
    known = Formulas(**of_list) if of_list else formulas()
    rows = []
    for exhibit in MUSEUM[:3] if quick else MUSEUM:
        verdict = Race(exhibit.x, known, **of_race).judge(exhibit.y)
        best = verdict.top(1)[0]
        row = (change, exhibit.key, verdict.verdict, best.share, best.name)
        rows.append((*row, float(verdict.rivals.sum())))
    return {"signs.csv": rows}
