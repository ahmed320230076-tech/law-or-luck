"""The README against results/ and the code: a changed result, setting or typing mistake fails.

A claim is a sentence of the README with {} where its numbers belong, followed by those numbers,
worked out here. What the words say is asserted beside it.
"""

import importlib
import json
import re
import shlex
from collections import Counter
from functools import cache
from pathlib import Path

import numpy as np
import pytest

import figures
import need
import no_law
import report
import run
from laworluck import cli
from laworluck.formulas import formulas
from laworluck.museum import BY_KEY, MUSEUM
from laworluck.race import LAW, MOST_NUMBERS, NO_FORMULA, SURE, UNDECIDED, Race
from laworluck.report import percent, show

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
README = (ROOT / "README.md").read_text(encoding="utf-8")
FOLDED = " ".join(README.split())
SETUP = json.loads((RESULTS / "setup.json").read_text(encoding="utf-8"))
WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def source(file):
    return (ROOT / file).read_text(encoding="utf-8")


def linked_file(target):
    """What a link of the README leads to. The badge leads to a page on GitHub, made from a file."""
    name = target.removeprefix("../../actions/workflows/").removesuffix("/badge.svg")
    return ROOT / (target if name == target else f".github/workflows/{name}")


@cache
def table(name):
    return report.read(RESULTS, name)


def rows(name, **wanted):
    return report.where(table(name), **wanted)


def at(exhibit, known=None):
    known = known or len(BY_KEY[exhibit].x)
    (row,) = rows("museum", exhibit=exhibit, known=known)
    return row


@cache
def everything():
    return formulas()


def opening():
    balmer, first = at("balmer"), at("balmer", 3)
    assert balmer["law_share"] == balmer["share"] and first["law_share"] == first["share"]
    yield (
        "Of {} different short formulas, his has {} of all the shares. Three of the four numbers "
        "would "
        "have done ({}).",
        f"{len(everything()):,}",
        percent(balmer["share"]),
        percent(first["share"]),
    )
    assert balmer["verdict"] == first["verdict"] == LAW and len(BY_KEY["balmer"].x) == 4
    later = rows("museum_later", exhibit="balmer")
    assert len(later) == 5
    off = max(abs(r["true"] / r["middle"] - 1) for r in later)
    yield (
        "The five lines that he heard of later lie within {}% of the forecast.",
        f"{100 * off:.2f}",
    )
    titius = at("titius")
    assert titius["verdict"] == UNDECIDED and report.strongest(titius)[0] == "any growth"
    yield (
        'The best short formula has {}. "Any growth", a curve with a free number, has {}.',
        percent(titius["share"]),
        percent(titius["growth"]),
    )
    later = rows("museum_later", exhibit="titius")
    assert len(later) == 3 and all(r["inside"] for r in later)
    assert all(r["high"] / r["low"] > 1.8 for r in later)  # a wide range
    kepler, modern = at("kepler"), at("kepler-modern")
    assert kepler["law_share"] == kepler["share"] and modern["law_share"] == modern["share"]
    yield (
        "Kepler's six planets, with his own numbers, leave his law at {}. With the numbers of "
        "today it "
        "has {}.",
        percent(kepler["share"]),
        percent(modern["share"]),
    )


def sure_and_wrong():
    people = at("population")
    assert people["verdict"] == NO_FORMULA and report.strongest(people)[0] == "any hyperbola"
    x = BY_KEY["population"].x
    (now,) = rows("museum_later", exhibit="population", x=2026)
    assert not now["inside"]
    yield (
        "For the people on earth from {} to {} it prefers a hyperbola and expects {} million for "
        "{}. The "
        "true number is about {} million.",
        x[0],
        x[-1],
        show(now["middle"]),
        now["x"],
        show(now["true"]),
    )
    found = {
        name: (cases, said, right)
        for name, cases, said, right in report.said_and_right(table("honest"))
    }
    cases, said, right = found["90% to 99%"]
    yield (
        "In {} made-up cases the formulas with shares of 90% to 99% were right in {}% of the "
        "cases. The "
        "program had said {}% on average.",
        f"{len(table('honest')):,}",
        f"{100 * right / cases:.1f}",
        f"{100 * said:.1f}",
    )
    for name, (cases, said, right) in found.items():
        low, high = figures.wilson(right, cases)
        assert low < said < high, name  # "about as often as it says"
    runs = rows("evolution_museum", exhibit="kepler")
    yield (
        "{} runs of the method from my course notebook on Kepler's numbers gave {} different "
        "formulas.",
        len(runs),
        len(set(report.column(runs, "formula"))),
    )


def how_it_works():
    ours = everything()
    assert (ours.length, ours.numbers, ours.signs) == (5, (1, 2, 3, 4), "+-*/^")
    yield (
        "A short formula has at most {} numbers and x's, like `x ^ (3 / 2)`, which has {}.",
        WORDS[5],
        WORDS[3],
    )
    yield "the numbers {}, {}, {} and {}.", *ours.numbers
    yield (
        "The program builds all {} of them and keeps each one once: {} are different, and {} "
        "differ in "
        "more than the unit.",
        *(f"{n:,}" for n in (ours.tried, ours.different, len(ours))),
    )
    race = Race([1.0, 2.0, 3.0])
    yield (
        "So {} kinds of curves with a free number are in the race as well",
        WORDS[len(race.rivals)],
    )
    assert race.rival_chance == pytest.approx(np.log(0.5 / 5))  # one half to the rivals
    yield (
        "with {} numbers that is {}, with {} numbers it is {}.",
        3,
        2 ** (3 - 1),
        10,
        2 ** (10 - 1),
    )
    sure = f"{100 * SURE:g}"
    yield (
        "*Law* means that one formula has at least {}%. *No short formula* means that the rivals "
        "together "
        "have at least {}%.",
        sure,
        sure,
    )
    yield "The range holds the next measured number with a chance of {}%", 90


def the_museum():
    few = [e for e in MUSEUM if len(e.x) == 3]
    assert [e.key for e in few] == ["coulomb"]
    yield "Coulomb, who showed only {} measurements", WORDS[len(few[0].x)]
    for key in ("kepler", "coulomb", "moseley"):
        assert at(key)["verdict"] == UNDECIDED and BY_KEY[key].law
    later = rows("museum_later", exhibit="balmer")
    assert not any(r["inside"] for r in later)
    assert all(r["true"] < r["low"] for r in later)  # "just outside"
    laws = [r for r in report.last(table("museum")).values() if r["verdict"] == LAW]
    bars = "nearly all one formula; most others belong to curves with a free number"
    assert {r["exhibit"] for r in laws} == {"balmer", "kepler-modern", "boyle"}
    yield (
        "![One bar for each of the {} sets of numbers: hydrogen, the planets measured today and "
        "Boyle's "
        f"air are {bars}]",
        len(MUSEUM),
    )


def no_law_and_need():
    assert no_law.IN_THE_RACE == ("any power", "any line", "any growth", "any hyperbola")
    yield (
        "The first {} truths are rivals of the race, the other {} are in no list of the program "
        "at all.",
        WORDS[4],
        WORDS[len(no_law.TRUTHS) - 4],
    )
    laws = rows("no_law", verdict=LAW)
    kinds = Counter(report.column(laws, "truth"))
    yield "It called {} of {} a law.", len(laws), f"{len(table('no_law')):,}"
    yield (
        "{} of these are lines and powers whose free number happened to be close to a simple one.",
        kinds["any line"] + kinds["any power"],
    )
    inside, known = report.in_range(rows("no_law", truth="bell"), "far")
    yield "only {}% of the far numbers lie in the range.", f"{100 * inside / known:.0f}"
    share = [
        100 * report.found_share(table("need"), n=n, noise=z) for n, z in ((4, 0.0001), (20, 0.03))
    ]
    assert share[1] == 50
    yield (
        "with errors of {}% {} numbers find {}% of the laws, with errors of {}% twenty numbers "
        "find half",
        "0.01",
        WORDS[4],
        f"{share[0]:.0f}",
        3,
    )
    exact_few = report.found_share(table("need"), n=4, noise=0.0001)
    assert exact_few > report.found_share(table("need"), n=20, noise=0.01)  # exact beats many
    yield (
        "Lines for errors from {}% to {}%:",
        f"{100 * min(need.NOISES):g}",
        f"{100 * max(need.NOISES):g}",
    )
    runs = rows("evolution", method="notebook")
    assert 0.4 < sum(report.column(runs, "found")) / len(runs) < 0.6  # "about half of the runs"


def choices_and_use():
    ours = {r["exhibit"]: r["verdict"] for r in rows("signs", change="as it is")}
    for key in ("balmer", "kepler-modern", "population"):
        changed = {r["change"] for r in rows("signs", exhibit=key) if r["verdict"] != ours[key]}
        assert changed == ({"without ^"} if key == "kepler-modern" else set())
    yield (
        "Python {} or newer.",
        re.search(r'requires-python = ">=([\d.]+)"', source("pyproject.toml"))[1],
    )
    yield "It takes {} to {} numbers", 3, MOST_NUMBERS
    minutes = sum(entry["seconds"] for entry in SETUP.values()) / 60
    yield "(about {} minutes on a laptop)", f"{minutes:.0f}"
    yield (
        "the formula behind {} exact points",
        len(importlib.import_module("laworluck.evolution").notebook_task()[0]),
    )
    yield "with seed {} it gives the notebook's own formula", 42  # test_cli.py checks it


def learned_and_limits():
    yield "all {} later lines miss the range", WORDS[len(rows("museum_later", exhibit="balmer"))]
    yield ("measured less exactly than the first {}.", WORDS[4])
    yield (
        "Not in the race: formulas with two free numbers, sines, and everything longer than {}.",
        WORDS[5],
    )
    assert "4" in at("balmer")["formula"]
    yield "The {} makes Balmer's formula short.", 4
    yield "is a choice, and so are the {} kinds of rivals.", WORDS[5]
    # test_formulas.py finds the pairs
    yield (
        "{} pairs among the {} shapes up to length {} are the same for every real x and stand in "
        "the list "
        "twice",
        "Five",
        f"{everything().per_length[:4].sum():,}",
        4,
    )


CLAIMS = (opening, sure_and_wrong, how_it_works, the_museum, no_law_and_need)
CLAIMS += (choices_and_use, learned_and_limits)

# Sentences with a number in them that no result could prove wrong: {sentence: reason}.
UNCHECKED = {
    "In 1766 Johann Daniel Titius": "history",
    "In 1885 the schoolteacher Johann Jakob Balmer found a formula for four colours of "
    "hydrogen.": "history",
    "in the formulas with shares of 90% to 99%": "the name of a class",
    "1. **Balmer's four numbers are enough.**": "said again with its numbers",
    "2. **The planets of 1766 are not.**": "history",
    "All three that were found later lie in it": "asserted in opening",
    "to the power 1.7031": "an example",
    "2<sup>n&minus;1</sup>": "the rule; test_race.py checks the shares",
    "All shares together are 100%.": "what a share is",
    "x<sup>3</sup> + x<sup>2</sup> + x": "the task of the notebook",
    "the four points lie near the diagonal. Right: about 90% of the later numbers": "asserted "
    "above",
    "The signs, the numbers 1 to 4, the length": "asserted in how_it_works",
    "For six numbers there is nearly always": "a way to say it",
    "The page's list had 13 formulas fewer than the Python list.": "an old version, not in "
    "results/",
    "in 1971": "history",
    "All x must be greater than 0": "test_race.py checks it",
    "the five kinds of curves with a free number |": "asserted in how_it_works",
}


@cache
def claimed(part):
    """(sentence as written in the code, sentence with its numbers) for every claim of a part."""
    return [(sentence, sentence.format(*values)) for sentence, *values in part()]


@pytest.mark.parametrize("part", CLAIMS, ids=lambda part: part.__name__)
def test_claims(part):
    for template, sentence in claimed(part):
        fixed = template.replace("{}", "").replace("90% to 99%", "").replace("(3 / 2)", "")
        assert not re.search(r"\d", fixed), f"a number not computed: {template}"
        assert sentence in FOLDED


def prose():
    """The README's own words: no result or code blocks, code, links, years or references."""
    text = re.sub(r"<!-- results:.*?<!-- /results -->", " ", README, flags=re.DOTALL)
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"^## References$.*?(?=^## License)", " ", text, flags=re.DOTALL | re.M)
    text = re.sub(r"`[^`]*`", lambda code: re.sub(r"\d", " ", code[0]), text)
    text = re.sub(r"!?\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\((?:[A-Z][^()]*\s)?\d{4}[^()]*\)", " ", text)
    text = re.sub(r"^\d\. ", "", text, flags=re.MULTILINE)  # the numbers of a list
    return " ".join(text.split())


def test_every_number_in_the_text_is_claimed():
    """ "One" and "two" are mostly plain words in this README, so they do not count here."""
    text = prose()
    sentences = [sentence for part in CLAIMS for _, sentence in claimed(part)] + list(UNCHECKED)
    sentences = [re.sub(r"`[^`]*`", lambda code: re.sub(r"\d", " ", code[0]), s) for s in sentences]
    sentences = [re.sub(r"^\d\. ", "", " ".join(s.split())) for s in sentences]
    spans = [m.span() for s in sentences for m in re.finditer(re.escape(s), text)]
    words = "|".join([*WORDS[3:], "twenty"])
    loose = [
        text[max(m.start() - 60, 0) : m.end() + 30]
        for m in re.finditer(rf"\d(?:[\d,.]*\d)?|\b(?:{words})\b", text, re.IGNORECASE)
        if not any(a <= m.start() and m.end() <= b for a, b in spans)
    ]
    assert not loose


def test_tables_and_summary_are_what_the_csv_files_give():
    assert report.main(["--check"]) == 0


def test_only_results_of_the_full_run_are_in_the_folder():
    modules = [importlib.import_module(name) for name in run.NAMES]
    files = {file for module in modules for file in module.FILES}
    here = {path.relative_to(RESULTS).as_posix() for path in RESULTS.rglob("*") if path.is_file()}
    assert here == {
        *files, *(f"figures/{name}.png" for name in figures.FIGURES), "setup.json", "summary.md"
    }  # fmt: skip
    assert set(SETUP) == set(run.NAMES)
    assert not any(entry["quick"] for entry in SETUP.values())
    for module, columns in ((m, m.FILES) for m in modules):
        # every job gives one row or more
        assert sum(len(table(Path(file).stem)) for file in columns) >= len(module.jobs(False))


def test_the_results_are_those_of_this_code():
    """The whole museum with all numbers known, worked out again."""
    for key, one in BY_KEY.items():
        verdict = Race(one.x).judge(one.y)
        row, best = at(key), verdict.top(1)[0]
        assert (row["verdict"], row["formula"]) == (verdict.verdict, best.name)
        assert row["share"] == pytest.approx(best.share, abs=2e-6)
        for new, was in zip(one.later, rows("museum_later", exhibit=key)):
            assert (new.x, new.y, new.year, new.who) == tuple(
                was[c] for c in ("x", "true", "year", "who")
            )
            assert was["middle"] == pytest.approx(verdict.forecast([new.x]).middle[0], rel=1e-5)
        assert len(one.later) == len(rows("museum_later", exhibit=key))
    (last,) = rows("speed", length=5, repeat=0)
    ours = everything()
    assert (last["tried"], last["different"], last["shapes"]) == (
        ours.tried,
        ours.different,
        len(ours),
    )


def test_the_sample_output(capsys):
    shown = re.search(r"The last command prints:\n\n```text\n(.*?)```", README, re.DOTALL)[1]
    assert cli.main(["museum", "titius", "--show", "3"]) == 0
    assert capsys.readouterr().out == shown


def test_the_commands_exist():
    blocks = re.findall(r"```bash\n(.*?)```", README, re.DOTALL)
    lines = [line for block in blocks for line in block.splitlines() if line.strip()]
    assert len(lines) == 8
    extras = re.findall(r"^(\w+) = \[", source("pyproject.toml").split("optional-dep")[1], re.M)
    assert set(re.findall(r"\.\[(\w+)\]", README)) == {"dev", "experiments"} <= set(extras)
    for line in lines:
        words = shlex.split(line.partition("#")[0])
        if words[:2] == ["law-or-luck", "museum"]:
            cli._museum_parser().parse_args(words[2:])
        elif words[0] == "law-or-luck":
            cli._file_parser().parse_args(words[1:])
        elif words[0] == "python":
            assert (ROOT / words[1]).is_file()
        else:
            assert words in (["pip", "install", "-e", name] for name in (".", ".[experiments]"))


def test_the_table_of_files_names_every_module():
    part = README.split("## Files")[1].split("\n## ")[0]
    named = re.findall(r"`src/laworluck/(\w+)\.py`", part)
    modules = {path.stem for path in (ROOT / "src" / "laworluck").glob("*.py")}
    assert sorted(named) == sorted(modules - {"__init__", "__main__"})
    scripts = re.search(r"^\| `web/` \| (.*) \|$", part, re.MULTILINE)[1]
    assert set(re.findall(r"`(\w+\.js)`", scripts)) == {p.name for p in ROOT.glob("web/*.js")}


def test_links_and_images():
    links = re.findall(r"(!?)\[([^\]]*)\]\(([^)]*)\)", README)
    links += re.findall(r"()\[(!\[[^\]]*\]\([^)]*\))\]\(([^)]*)\)", README)  # a picture as a link
    assert len(links) > 8
    for image, alt, target in links:
        if target.startswith("#"):
            titles = re.findall(r"^#+ (.*)$", README, re.MULTILINE)
            assert target[1:] in {
                re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles
            }
        elif not target.startswith("https://"):
            assert linked_file(target).exists(), target
        assert alt.strip() or not image, target


def test_the_page_loads_nothing_from_the_internet():
    for path in [*ROOT.glob("web/*.js"), ROOT / "web" / "index.html", ROOT / "web" / "style.css"]:
        code = re.sub(r"<a\s[^>]*>", "", path.read_text(encoding="utf-8"))
        if path.name == "museum.js":  # the sources, shown as links
            code = re.sub(r'"source":"[^"]*"', "", code)
        code = code.replace('"http://www.w3.org/2000/svg"', "")  # the name of a format
        found = re.search(r"""https?:|["'(]//\w|@import|\bfetch\(|XMLHttpRequest""", code)
        assert not found, path.name


def test_hard_words_stay_out_of_the_text():
    for word in ("posterior", "likelihood", "Bayes factor", "kernel", "marginal"):
        assert word not in README.split("## References")[0]
