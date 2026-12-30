"""Tables from the CSV files: results/summary.md and the blocks in the README.

python experiments/report.py [--results results] [--readme README.md] [--check]

A block in the README is a pair of marks, <!-- results:NAME --> and <!-- /results -->, each on its
own line. Everything between them is written again. The project's README is only filled from the
project's own results: for another folder name a file with --readme, or only its summary is written.
--check writes nothing and ends with 1 when the README or the summary is not what the CSV files
give. A table whose file is missing is left out (in the README: left as it is), the rest is made,
and the command ends with 1.
"""

import argparse
import csv
import importlib
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT / "src"))  # the experiment modules import the package

from laworluck.museum import BY_KEY, MUSEUM  # noqa: E402
from laworluck.race import LAW, NO_FORMULA, UNDECIDED  # noqa: E402
from laworluck.report import percent  # noqa: E402

MARK = re.compile(r"(<!-- results:(\S+?) -->\n)(.*?)(<!-- /results -->)", re.DOTALL)
# The files that are not named like the experiment that writes them.
OWNER = {"museum_later": "museum", "evolution_museum": "evolution"}
CLASSES = ((0, 0.5, "under 50%"), (0.5, 0.9, "50% to 90%"), (0.9, 0.99, "90% to 99%"),
           (0.99, 1.01, "99% or more"))  # fmt: skip
RIVALS = ("power", "growth", "line", "hyperbola", "smooth_curve")
PLACES = {"inside": "inside the known range", "near": "at 1.5 times the largest x",
          "far": "at 3 times the largest x"}  # fmt: skip


class ReportError(Exception):
    """The message is meant for the user."""


# Reading.


def value(text):
    for kind in (int, float):
        try:
            return kind(text)
        except ValueError:
            pass
    return text or None


def read(folder, name):
    """The rows of name.csv, as dicts. The columns must be the ones the experiment writes."""
    experiment, file = OWNER.get(name, name), f"{name}.csv"
    command = f"python experiments/run.py --only {experiment}"
    if not (folder / file).exists():
        raise ReportError(f"{file} is missing in {folder.name}. Make it with: {command}")
    columns = list(importlib.import_module(experiment).FILES[file])
    with open(folder / file, newline="", encoding="utf-8") as stream:
        rows = list(csv.reader(stream))
    if not rows or rows[0] != columns:
        expected = ",".join(columns)
        raise ReportError(f"{file}: the columns must be {expected}. Make it again with: {command}")
    if len(rows) == 1:
        raise ReportError(f"{file} has no rows. Make it again with: {command}")
    return [
        {
            # A formula can be a single number, such as 1.
            key: text if key in ("formula", "truth") else value(text)
            for key, text in zip(columns, row, strict=True)
        }
        for row in rows[1:]
    ]


def where(rows, **wanted):
    return [row for row in rows if all(row[key] == value for key, value in wanted.items())]


def grouped(rows, key):
    """{value of `key`: the rows that have it}, in the order in which they come."""
    groups = {}
    for row in rows:
        groups.setdefault(row[key], []).append(row)
    return groups


def column(rows, key):
    return [row[key] for row in rows]


def median(rows, key):
    return float(np.median(column(rows, key)))


def last(rows):
    """{exhibit: its row with all numbers known}"""
    return {key: group[-1] for key, group in grouped(rows, "exhibit").items()}


def strongest(row):
    """(name of the strongest rival, its share)"""
    best = max(RIVALS, key=lambda name: row[name])
    return "any " + best.replace("_", " "), row[best]


def free(row):
    """The share of all rivals together."""
    return sum(row[name] for name in RIVALS)


def in_range(rows, key):
    """The later numbers inside the 90% range, among those that exist: (inside, all)."""
    known = [row[key] for row in rows if row[key] is not None]
    return sum(known), len(known)


# Writing.


def whole(part, all_of_them):
    """A share in percent; never 100% or 0% for something that is neither."""
    share = part / all_of_them
    if 0 < share < 0.005 or 0.995 <= share < 1:
        return f"{100 * share:.1f}%"
    return f"{100 * share:.0f}%"


def table(header, rows, left=(0,)):
    """A Markdown table. `header`: names with '|' between; the columns in `left` hold words."""
    header = header.split("|")
    align = ["---" if i in left else "--:" for i in range(len(header))]
    lines = [header, align, *rows]
    return "".join("| " + " | ".join(map(str, line)) + " |\n" for line in lines)


def under(*sentences):
    """The short text below a table."""
    return "\n" + " ".join(s for s in sentences if s) + "\n"


# The blocks of the README.


def museum_block(folder, full=False):
    later = grouped(read(folder, "museum_later"), "exhibit")
    lines = []
    for key, row in last(read(folder, "museum")).items():
        one = BY_KEY[key]
        rival, share = strongest(row)
        after = later.get(key, [])
        hits = f"{sum(column(after, 'inside'))} of {len(after)}" if after else "-"
        cells = [f"{one.name}, {one.year}", row["known"], row["verdict"], f"`{row['formula']}`"]
        lines.append([*cells, percent(row["share"]), f"{rival}: {percent(share)}", hits])
    header = "Numbers|How many|Verdict|Best formula|Its share|Strongest rival|Later ones in range"
    return table(header, lines, left=(0, 2, 3, 5)) + under(
        "The unit in front of each formula is left out. Later ones: numbers measured afterwards, "
        "and how many of them lie in the 90% range of the forecast."
    )


HISTORY = ("balmer", "kepler", "kepler-modern", "boyle", "titius")


def history_block(folder, full=False):
    rows = grouped(read(folder, "museum"), "exhibit")
    keys = list(rows) if full else [key for key in HISTORY if key in rows]
    most = max(row["known"] for key in keys for row in rows[key])
    steps = range(3, most + 1) if full else [3, 4, 5, 6, 12, 18, 25]
    lines = []
    for key in keys:
        of = {row["known"]: percent(row["share"]) for row in rows[key]}
        lines.append([f"{BY_KEY[key].name}, {BY_KEY[key].year}", *(of.get(n, "") for n in steps)])
    return table("Numbers known|" + "|".join(map(str, steps)), lines) + under(
        "The share of the likeliest formula after the first 3, 4, 5, ... numbers. It need not be "
        "the same formula each time."
    )


def said_and_right(rows):
    """For every class of shares: (name, cases, what was said on average, how often right)."""
    out = []
    for low, high, name in CLASSES:
        here = [row for row in rows if low <= row["share"] < high]
        if here:
            said = float(np.mean(column(here, "share")))
            out.append((name, len(here), said, sum(column(here, "right"))))
    return out


def honest_block(folder, full=False):
    rows = read(folder, "honest")
    lines = [
        [name, f"{cases:,}", f"{100 * said:.1f}%", f"{100 * right / cases:.1f}%", f"{right:,}"]
        for name, cases, said, right in said_and_right(rows)
    ]
    header = "Share of the best formula|Cases|Said on average|Right|Right, cases"
    text = table(header, lines)
    ranges = []
    for key, place in PLACES.items():
        inside, known = in_range(rows, key)
        ranges.append(f"{100 * inside / known:.1f}% {place}")
    text += under(
        "Right: the best formula is the one that made the numbers.",
        f"Of the later numbers, these lie in the 90% range: {', '.join(ranges)}.",
    )
    return text + (honest_by(rows) if full else "")


def honest_by(rows):
    """Longer version: the ranges for every count of numbers and every size of the errors."""

    def cell(here, place):
        inside, known = in_range(here, place)
        return f"{100 * inside / known:.1f}%" if known else "-"

    lines = [[f"{n} numbers", *(cell(here, place) for place in PLACES)]
             for n, here in grouped(rows, "n").items()]  # fmt: skip
    lines += [[f"errors of {100 * z:g}%", *(cell(here, place) for place in PLACES)]
              for z, here in grouped(rows, "noise").items()]  # fmt: skip
    return "\n" + table("Cases with|" + "|".join(PLACES.values()), lines)


VERDICTS = (NO_FORMULA, UNDECIDED, LAW)


def no_law_block(folder, full=False):
    rows = read(folder, "no_law")
    lines = []
    for truth, here in grouped(rows, "truth").items():
        counts = Counter(column(here, "verdict"))
        ranges = [whole(*in_range(here, place)) for place in PLACES]
        lines.append([truth, len(here), *(counts[verdict] for verdict in VERDICTS), *ranges])
    header = "Truth|Cases|No short formula|Undecided|Law|" + "|".join(PLACES.values())
    laws = Counter(column(rows, "verdict"))[LAW]
    text = table(header, lines) + under(
        f"Called a law, all of them wrongly: {laws} of {len(rows):,}. The last three columns: how "
        "many of the later numbers lie in the 90% range."
    )
    return text + (no_law_names(rows) if full else "")


def no_law_names(rows):
    laws = where(rows, verdict=LAW)
    lines = [
        [row["truth"], row["n"], f"{100 * row['noise']:g}%", f"`{row['formula']}`",
         percent(row["share"])]
        for row in laws
    ]  # fmt: skip
    return "\nThe wrong laws:\n\n" + table("Truth|Numbers|Errors|Called|Share", lines, left=(0, 3))


def found_share(rows, **wanted):
    need = importlib.import_module("need")
    here = where(rows, **wanted)
    return sum(map(need.found, here)) / len(here)


def need_block(folder, full=False):
    rows = read(folder, "need")
    counts, noises = (list(grouped(rows, key)) for key in ("n", "noise"))
    header = "Errors|" + "|".join(f"{n} numbers" for n in counts)

    def lines(**wanted):
        return [
            [f"{100 * z:g}%", *(f"{100 * found_share(rows, n=n, noise=z, **wanted):.0f}%"
                                for n in counts)]
            for z in noises
        ]  # fmt: skip

    laws = where(rows, verdict=LAW)
    wrong = sum(row["right"] == 0 for row in laws)
    each = len(where(rows, n=counts[0], noise=noises[0]))
    text = table(header, lines()) + under(
        f"How often a true short formula is found and called a law ({each} random ones for each "
        f"number in the table, of length 2 to 5). Of {len(laws):,} laws that were called, {wrong} "
        "were the wrong formula."
    )
    if full:
        for length in grouped(rows, "length"):
            text += f"\nLength {length}:\n\n" + table(header, lines(length=length))
    return text


def evolution_block(folder, full=False):
    rows, museum = read(folder, "evolution"), read(folder, "evolution_museum")
    lines = []
    names = {"notebook": "Evolution, as in my notebook", "all": "Trying every formula"}
    for method, name in names.items():
        here = where(rows, method=method)
        found = sum(column(here, "found"))
        seconds, looked = median(here, "seconds"), median(here, "looked_at")
        finds = "always" if method == "all" and found else f"{found} of {len(here)} runs"
        lines.append([name, finds, f"{seconds:.2f}", f"{looked:,.0f}"])
    header = "Method|Finds the formula|Seconds|Formulas looked at"
    text = table(header, lines)
    for key, here in grouped(museum, "exhibit").items():
        winners = len(set(column(here, "formula")))
        errors = column(here, "error")
        text += (
            f"\n{BY_KEY[key].name}, {BY_KEY[key].year}: {len(here)} runs of the evolution give "
            f"{winners} different formulas, with errors from {percent(min(errors))} to "
            f"{percent(max(errors))}.\n"
        )
    return text


def signs_block(folder, full=False):
    rows = read(folder, "signs")
    changes = grouped(rows, "change")
    ours = {row["exhibit"]: row["verdict"] for row in changes["as it is"]}
    lines = []
    for change, here in changes.items():
        if change == "as it is":
            continue
        other = [row for row in here if row["verdict"] != ours[row["exhibit"]]]
        moved = "; ".join(f"{row['exhibit']}: {row['verdict']}" for row in other) or "-"
        lines.append([change, f"{len(here) - len(other)} of {len(here)}", moved])
    return table("Change|Same verdict|What changes", lines, left=(0, 2)) + under(
        "The names are those of the command `law-or-luck museum`."
    )


def speed_block(folder, full=False):
    lines = []
    for length, here in grouped(read(folder, "speed"), "length").items():
        row = here[0]
        counts = [f"{row[key]:,}" for key in ("tried", "different", "shapes")]
        seconds = [f"{median(here, key):.3f}" for key in ("seconds_list", "seconds_x", "seconds_y")]
        lines.append([length, *counts, *seconds])
    header = "Length up to|Tried|Different|Shapes|Seconds: the list|New x|New y"
    return table(header, lines) + under("Median of three runs, with the six numbers of Kepler.")


def sources_table(folder, full=True):
    lines = [
        [f"{one.name}, {one.year}", one.x_name, one.y_name, len(one.x), len(one.later),
         " ".join(f"[{n}]({url})" for n, url in enumerate(one.source.split(), 1))]
        for one in MUSEUM
    ]  # fmt: skip
    return table("Numbers|x|y|Known|Later|Source", lines, left=(0, 1, 2, 5))


def later_table(folder, full=True):
    from laworluck.report import show

    lines = [
        [BY_KEY[row["exhibit"]].name, f"{row['x']:g}", f"{row['year']}, {row['who']}",
         *(show(row[key]) for key in ("low", "middle", "high", "true")),
         "yes" if row["inside"] else "no", percent(abs(row["true"] / row["middle"] - 1))]
        for row in read(folder, "museum_later")
    ]  # fmt: skip
    header = "Numbers|x|When, who|Low|Middle|High|Measured|Inside|Away from the middle"
    return table(header, lines, left=(0, 2))


BLOCKS = {
    "museum": ("The museum", museum_block),
    "history": ("The museum, number by number", history_block),
    "honest": ("Are the shares honest?", honest_block),
    "no_law": ("Truths that are no short formula", no_law_block),
    "need": ("What it needs to find a law", need_block),
    "evolution": ("Evolution against trying everything", evolution_block),
    "signs": ("Other choices", signs_block),
    "speed": ("Time", speed_block),
}
EXTRA = {"The later numbers": later_table, "Where the numbers come from": sources_table}


# The summary, the README and the command.


def made(make, folder, full, missing):
    """The table, or None with the reason added to `missing`."""
    try:
        return make(folder, full)
    except ReportError as error:
        missing.append(str(error))
        return None


def summary_text(folder, missing):
    parts = ["# Results\n\nWritten by `python experiments/report.py` from the CSV files here.\n"]
    for title, make in [*BLOCKS.values(), *EXTRA.items()]:
        body = made(make, folder, True, missing) or "Not made: a file is missing or not right.\n"
        parts.append(f"## {title}\n\n{body}")
    return "\n".join(parts)


def fill(text, folder, missing):
    """The README with every block written again, and the names of the blocks that changed."""
    changed = []

    def block(match):
        name = match[2]
        if name not in BLOCKS:
            raise ReportError(f"unknown block in the README: {name}")
        if "<!-- results:" in match[3]:
            raise ReportError(f"the block {name} in the README has no end mark")
        body = made(BLOCKS[name][1], folder, False, missing)
        if body is None:
            return match[0]
        if body != match[3]:
            changed.append(name)
        return match[1] + body + match[4]

    filled, count = MARK.subn(block, text)
    if count != text.count("<!-- results:"):
        raise ReportError("a results block in the README is not closed, or not on its own line")
    return filled, changed


def parse(argv):
    parser = argparse.ArgumentParser(description="Tables from the CSV files of the experiments.")
    parser.add_argument("--results", type=Path, default=PROJECT / "results")
    parser.add_argument("--readme", type=Path, help="README.md for the project's own results")
    parser.add_argument("--check", action="store_true", help="write nothing; 1 if out of date")
    args = parser.parse_args(argv)
    if args.readme is None and args.results.resolve() == PROJECT / "results":
        args.readme = PROJECT / "README.md"
    return args


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


def main(argv=None):
    """Exit code 0; 1 if something is missing, wrong or (with --check) out of date."""
    args = parse(argv)
    missing = []
    try:
        if not args.results.is_dir():
            raise ReportError(f"there is no folder {args.results.name}")
        readme, changed = None, []
        if args.readme is not None and args.readme.exists():
            readme, changed = fill(args.readme.read_text(encoding="utf-8"), args.results, missing)
    except ReportError as error:
        print(error, file=sys.stderr)
        return 1
    summary = summary_text(args.results, missing)
    for message in dict.fromkeys(missing):
        print(message, file=sys.stderr)
    path = args.results / "summary.md"
    if args.check:
        old = path.read_text(encoding="utf-8") if path.exists() else None
        stale = [f"the README block {name}" for name in changed]
        stale += ["summary.md"] if old != summary else []
        if stale:
            print(f"Not what the CSV files give: {', '.join(stale)}.", file=sys.stderr)
        return 1 if stale or missing else 0
    write(path, summary)
    if changed:
        write(args.readme, readme)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
