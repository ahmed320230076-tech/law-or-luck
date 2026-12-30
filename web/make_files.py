"""Write museum.js (the numbers of museum.py for the page) and fixtures.json (what the Python
program says about them, to compare laws.js with).

    python web/make_files.py          write both
    python web/make_files.py --check  exit with 1 if one of them is not up to date
"""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np
from scipy.special import stdtr

WEB = Path(__file__).resolve().parent
sys.path.append(str(WEB.parent / "src"))

from laworluck.formulas import Formulas, formulas  # noqa: E402
from laworluck.museum import MUSEUM  # noqa: E402
from laworluck.race import Race  # noqa: E402

NAMED = 60  # so many names of the list are compared, spread over all of it
HEAD = "/* Written by make_files.py from src/laworluck/museum.py. Not made by hand. */\n"


def museum_js():
    rows = [
        {key: value for key, value in asdict(one).items() if key != "law"}
        | {"later": [{"x": later.x, "y": later.y} for later in one.later]}
        for one in MUSEUM
    ]
    lines = ",\n".join("  " + json.dumps(row, separators=(",", ":")) for row in rows)
    return (
        f'{HEAD}(function () {{\n  "use strict";\n  const museum = [\n{lines},\n  ];\n'
        '  if (typeof module === "object") module.exports = museum;\n'
        "  else globalThis.Museum = museum;\n})();\n"
    )


def counts(some):
    which = np.linspace(0, len(some) - 1, NAMED).astype(int)
    return {
        "tried": some.tried,
        "different": some.different,
        "per_length": some.per_length,
        "names": [[int(k), some.name(k)] for k in which],
    }


def judged(exhibit, known):
    x = exhibit.x[:known]
    verdict = Race(x).judge(exhibit.y[:known])
    best = verdict.top(3)
    new = [float(np.mean(x)), 1.4 * max(x), *(later.x for later in exhibit.later[-1:])]
    f = verdict.forecast(new)
    return {
        "key": exhibit.key,
        "known": known,
        "verdict": verdict.verdict,
        "in_race": len(verdict.shares),
        "top": [[row.name, row.share, row.unit, row.error] for row in best],
        "rivals": verdict.rivals,
        "new": new,
        "forecast": np.transpose(f),
    }


def fixtures():
    cases = []
    for exhibit in MUSEUM:
        n = len(exhibit.x)
        cases += [judged(exhibit, known) for known in sorted({3, 4, (n + 3) // 2, n} - {n + 1})]
    t = [-40.0, -3.0, -0.7, 0.0, 0.2, 1.5, 12.0]
    return {
        "list": counts(formulas()),
        "few": counts(Formulas(4, (1, 2, 3), "+-*/")),
        "cases": cases,
        "student": [[a, free, float(stdtr(free, a))] for free in (2, 3, 5, 24, 59) for a in t],
    }


def plain(value):
    """Arrays to lists; numbers with 10 digits, so that the file stays small."""
    if isinstance(value, dict):
        return {key: plain(v) for key, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [plain(v) for v in value]
    if isinstance(value, (float, np.floating)):
        return float(f"{value:.10g}")
    return int(value) if isinstance(value, np.integer) else value


def same(old, new):
    """Equal up to the last digits, which may differ from one computer to another."""
    if isinstance(new, dict):
        return (
            isinstance(old, dict)
            and old.keys() == new.keys()
            and all(same(old[k], new[k]) for k in new)
        )
    if isinstance(new, list):
        return isinstance(old, list) and len(old) == len(new) and all(map(same, old, new))
    if isinstance(new, float):
        return isinstance(old, (int, float)) and abs(old - new) <= 1e-6 * max(1e-3, abs(new))
    return old == new


def same_case(old, new):
    """The limits of laws.test.mjs. Computers round powers differently in the last digit: then a few
    of 170,000 formulas drop out of the race or come in, and the sample of the others changes."""
    if not isinstance(old, dict) or old.keys() != new.keys():
        return False
    if not all(same(old[key], new[key]) for key in new.keys() - {"in_race", "rivals", "forecast"}):
        return False
    if abs(old["in_race"] - new["in_race"]) > 1e-4 * new["in_race"]:
        return False
    if np.shape(old["forecast"]) != np.shape(new["forecast"]):
        return False
    was, now = np.array(old["forecast"]), np.array(new["forecast"])
    part = np.maximum(1e-4, 2e-3 * np.log(np.abs(now[:, 2] / now[:, 0])))[:, None]
    return bool(
        np.allclose(old["rivals"], new["rivals"], rtol=0, atol=1e-6)
        and np.all(np.abs(was[:, :3] / now[:, :3] - 1) <= part)
        and np.all(np.abs(was[:, 3] - now[:, 3]) <= 1e-3)
    )


def same_answers(old, new):
    rest = [{key: v for key, v in one.items() if key != "cases"} for one in (old, new)]
    cases = old.get("cases", [])
    return (
        same(*rest) and len(cases) == len(new["cases"]) and all(map(same_case, cases, new["cases"]))
    )


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Write museum.js and fixtures.json.")
    parser.add_argument("--check", action="store_true", help="only say whether they are current")
    check = parser.parse_args(arguments).check

    museum, data = WEB / "museum.js", WEB / "fixtures.json"
    text, answers = museum_js(), plain(fixtures())
    if not check:
        museum.write_text(text, encoding="utf-8", newline="\n")
        compact = json.dumps(answers, separators=(",", ":")) + "\n"
        data.write_text(compact, encoding="utf-8", newline="\n")
        print("wrote museum.js and fixtures.json")
        return 0
    stale = []
    if not museum.is_file() or museum.read_text(encoding="utf-8") != text:
        stale.append("museum.js")
    if not data.is_file() or not same_answers(
        json.loads(data.read_text(encoding="utf-8")), answers
    ):
        stale.append("fixtures.json")
    if stale:
        print(f"{' and '.join(stale)} not up to date: run python web/make_files.py")
        return 1
    print("museum.js and fixtures.json are up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
