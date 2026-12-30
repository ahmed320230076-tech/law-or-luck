"""The tables and figures, from small hand-made CSV files."""

import csv
import importlib

import pytest
from matplotlib import style
from matplotlib.text import Text
from PIL import Image

import figures
import report


def write_rows(folder, name, rows):
    """rows: dicts with the columns that matter; the others stay empty."""
    module = importlib.import_module(report.OWNER.get(name, name))
    columns = module.FILES[f"{name}.csv"]
    assert all(set(row) <= set(columns) for row in rows)
    with open(folder / f"{name}.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows([[row.get(column, "") for column in columns] for row in rows])


def museum_row(exhibit, known, verdict, share, formula, *rivals):
    names = report.RIVALS
    return {"exhibit": exhibit, "known": known, "verdict": verdict, "share": share,
            "formula": formula} | dict(zip(names, rivals))  # fmt: skip


def everything(folder):
    write_rows(folder, "museum", [
        museum_row("titius", 3, "undecided", 0.38, "x", 0.1, 0.1, 0.1, 0.1, 0.1),
        museum_row("titius", 6, "undecided", 0.08, "4 + (2 ^ x)", 0, 0.6, 0, 0, 0.02),
        museum_row("balmer", 3, "law", 0.9995, "1", 0, 0, 0, 0, 0),
        museum_row("balmer", 4, "law", 1.0, "x / (x - (4 / x))", 0, 0, 0, 0, 0),
        museum_row("coulomb", 3, "undecided", 0.03, "1 / (x * x)", 0.5, 0.1, 0, 0, 0.1),
    ])  # fmt: skip
    write_rows(folder, "museum_later", [
        {"exhibit": e, "x": x, "year": 1800, "who": "who", "low": low, "middle": middle,
         "high": high, "true": true, "inside": inside}
        for e, x, low, middle, high, true, inside in (
            ("titius", 8, 1500, 2400, 3600, 2867, 1),
            ("titius", 5, 334, 442, 608, 414, 1),
            ("titius", 9, 2500, 4127, 7200, 9000, 0),
            ("balmer", 7, 3969.4, 3969.6, 3969.8, 3969, 0))
    ])  # fmt: skip
    shares = [(0.2, 0), (0.4, 1), (0.6, 1), (0.8, 0), (0.95, 1), (0.97, 1), (0.99, 1), (1.0, 1)]
    write_rows(folder, "honest", [
        {"n": 4 if k < 4 else 6, "noise": 0.01, "share": share, "right": right, "formula": "x",
         "inside": 1, "near": int(k < 6), "far": "" if k > 3 else int(k == 0)}
        for k, (share, right) in enumerate(shares)
    ])  # fmt: skip
    write_rows(folder, "no_law", [
        {"truth": truth, "n": 6, "noise": 0.05, "verdict": verdict, "share": 0.93, "formula": "1",
         "inside": 1, "near": 1, "far": far}
        for truth, verdict, far in (("bell", "law", 0), ("bell", "undecided", 0),
                                    ("any line", "no short formula", 1), ("bell", "undecided", 1))
    ])  # fmt: skip
    write_rows(folder, "need", [
        {"length": length, "n": n, "noise": noise, "verdict": verdict, "right": right}
        for noise in (0.0001, 0.03) for n in (3, 20) for length in (2, 5)
        for verdict, right in (("law", int(length == 2)), ("law" if n == 20 else "undecided", 1))
    ])  # fmt: skip
    write_rows(folder, "evolution", [
        {"method": method, "seed": seed, "found": found, "seconds": seconds, "looked_at": looked}
        for method, seed, found, seconds, looked in (
            ("all", 0, 1, 0.25, 100000), ("notebook", 1, 1, 0.1, 1440),
            ("notebook", 2, 0, 0.3, 1440))
    ])  # fmt: skip
    write_rows(folder, "evolution_museum", [
        {"exhibit": "kepler", "seed": seed, "formula": formula, "error": error}
        for seed, formula, error in ((1, "x", 0.005), (2, "x", 0.005), (3, "1 + x", 0.12))
    ])  # fmt: skip
    write_rows(folder, "signs", [
        {"change": change, "exhibit": exhibit, "verdict": verdict}
        for change, first, second in (("as it is", "law", "undecided"), ("without ^", "law", "law"),
                                      ("numbers 1 to 3", "law", "undecided"))
        for exhibit, verdict in (("balmer", first), ("kepler", second))
    ])  # fmt: skip
    write_rows(folder, "speed", [
        {"length": 5, "repeat": repeat, "tried": 1295365, "different": 5, "shapes": 2,
         "seconds_list": seconds, "seconds_x": 0.06, "seconds_y": 0.02}
        for repeat, seconds in enumerate((3.0, 9.0, 2.9))
    ])  # fmt: skip
    return folder


@pytest.fixture(scope="module")
def folder(tmp_path_factory):
    return everything(tmp_path_factory.mktemp("results"))


def block(name, folder, full=False):
    return report.BLOCKS[name][1](folder, full)


def rows_of(text):
    lines = [line for line in text.splitlines() if line.startswith("| ")]
    return [[cell.strip() for cell in line.split("|")[1:-1]] for line in lines[2:]]


def test_the_museum_with_all_numbers_known(folder):
    rows = {row[0]: row[1:] for row in rows_of(block("museum", folder))}
    titius = ["6", "undecided", "`4 + (2 ^ x)`", "8.0%", "any growth: 60.0%", "2 of 3"]
    assert rows["The distances of the planets, 1766"] == titius
    assert rows["The colours of hydrogen, 1885"][3] == "over 99.9%"
    assert rows["Two charged balls push each other, 1785"][-1] == "-"


def test_the_history_and_a_formula_that_is_a_number(folder):
    short, long = (rows_of(block("history", folder, full)) for full in (False, True))
    assert short[0][:3] == ["The colours of hydrogen, 1885", "over 99.9%", "over 99.9%"]
    assert long[0] == ["The distances of the planets, 1766", "38.0%", "", "", "8.0%"]
    assert report.read(folder, "museum")[2]["formula"] == "1"  # not a number


def test_honest_in_classes(folder):
    text = block("honest", folder)
    assert rows_of(text) == [
        ["under 50%", "2", "30.0%", "50.0%", "1"],
        ["50% to 90%", "2", "70.0%", "50.0%", "1"],
        ["90% to 99%", "2", "96.0%", "100.0%", "2"],
        ["99% or more", "2", "99.5%", "100.0%", "2"],
    ]
    assert "100.0% inside the known range, 75.0% at 1.5 times the largest x, 25.0% at 3 " in text
    full = block("honest", folder, True)
    assert (
        "| 6 numbers | 100.0% | 50.0% |" not in text and "| 4 numbers | 100.0% | 100.0% |" in full
    )


def test_a_place_without_any_known_value_is_no_number(folder):
    rows = [row for row in report.read(folder, "honest") if row["n"] == 6]
    assert report.in_range(rows, "far") == (0, 0)
    assert "| 6 numbers | 100.0% | 50.0% | - |" in block("honest", folder, True)


def test_no_law(folder):
    text = block("no_law", folder)
    assert rows_of(text) == [
        ["bell", "3", "0", "2", "1", "100%", "100%", "33%"],
        ["any line", "1", "1", "0", "0", "100%", "100%", "100%"],
    ]
    assert "all of them wrongly: 1 of 4." in text
    assert "| bell | 6 | 5% | `1` | 93.0% |" in block("no_law", folder, True)


def test_need_counts_right_laws_only(folder):
    text = block("need", folder)
    assert rows_of(text) == [["0.01%", "25%", "75%"], ["3%", "25%", "75%"]]
    assert "(4 random ones for each number" in text
    assert "Of 12 laws that were called, 4 were the wrong formula." in text
    assert "Length 5:\n\n| Errors | 3 numbers | 20 numbers |" in block("need", folder, True)


def test_evolution(folder):
    text = block("evolution", folder)
    assert rows_of(text) == [
        ["Evolution, as in my notebook", "1 of 2 runs", "0.20", "1,440"],
        ["Trying every formula", "always", "0.25", "100,000"],
    ]
    assert (
        "3 runs of the evolution give 2 different formulas, with errors from 0.5% to 12.0%" in text
    )


def test_signs_and_speed(folder):
    assert rows_of(block("signs", folder)) == [
        ["without ^", "1 of 2", "kepler: law"],
        ["numbers 1 to 3", "2 of 2", "-"],
    ]
    assert rows_of(block("speed", folder)) == [
        ["5", "1,295,365", "5", "2", "3.000", "0.060", "0.020"]
    ]


def test_whole_percent_is_never_all_for_something_that_is_not():
    assert [report.whole(*pair) for pair in ((1, 1), (0, 5), (999, 1000), (1, 1000), (1, 3))] == [
        "100%", "0%", "99.9%", "0.1%", "33%"]  # fmt: skip


# Writing and checking.


def readme(tmp_path, names=report.BLOCKS):
    path = tmp_path / "README.md"
    marks = [f"<!-- results:{name} -->\n<!-- /results -->\n" for name in names]
    path.write_text("Text.\n\n" + "\n".join(marks), encoding="utf-8")
    return path


def test_readme_and_summary_are_written_and_checked(tmp_path, capsys):
    folder = everything(tmp_path)
    path = readme(tmp_path)
    argv = ["--results", str(folder), "--readme", str(path)]
    assert report.main([*argv, "--check"]) == 1
    assert "the README block museum" in capsys.readouterr().err
    assert report.main(argv) == 0
    assert report.main([*argv, "--check"]) == 0
    assert "| bell |" in path.read_text(encoding="utf-8")
    summary = folder / "summary.md"
    assert "## Where the numbers come from" in summary.read_text(encoding="utf-8")
    summary.write_text("other", encoding="utf-8")
    assert report.main([*argv, "--check"]) == 1
    assert "summary.md" in capsys.readouterr().err


def test_a_missing_or_wrong_file_is_told_and_the_rest_is_made(tmp_path, capsys):
    folder = everything(tmp_path)
    (folder / "speed.csv").unlink()
    (folder / "need.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    path = readme(tmp_path)
    assert report.main(["--results", str(folder), "--readme", str(path)]) == 1
    message = capsys.readouterr().err
    assert "speed.csv is missing" in message and "need.csv: the columns must be length," in message
    text = path.read_text(encoding="utf-8")
    assert "<!-- results:speed -->\n<!-- /results -->" in text and "| bell |" in text


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("<!-- results:nothing -->\n<!-- /results -->", "unknown block"),
        ("<!-- results:speed -->\n", "not closed"),
        ("<!-- results:speed -->\n<!-- results:need -->\n<!-- /results -->", "no end mark"),
    ],
)
def test_bad_marks(tmp_path, capsys, text, message):
    folder = everything(tmp_path)
    (tmp_path / "README.md").write_text(text, encoding="utf-8")
    argv = ["--results", str(folder), "--readme", str(tmp_path / "README.md")]
    assert report.main(argv) == 1
    assert message in capsys.readouterr().err


# Figures.


def draw(name, folder):
    with style.context(["default", figures.STYLE]):
        return figures.FIGURES[name](folder)


def texts(figure):
    return [text.get_text() for text in figure.findobj(Text) if text.get_text()]


def with_mark(figure, mark):
    return figure.findobj(lambda artist: artist.get_gid() == mark)


def test_the_story_shows_the_known_and_the_later_numbers(folder):
    figure = draw("story", folder)
    known, later = (with_mark(figure, mark) for mark in ("known", "later"))
    assert [len(dots.get_offsets()) for dots in known] == [6, 4]
    assert later[0].get_offsets().tolist() == [[8, 2867], [5, 414], [9, 9000]]
    assert {"Uranus", "Ceres", "Neptune"} <= set(texts(figure))


def test_the_story_stops_when_its_titles_are_wrong(tmp_path):
    everything(tmp_path)
    write_rows(tmp_path, "museum", [museum_row(e, 6, "law", 1, "x", 0, 0, 0, 0, 0)
                                    for e in ("titius", "balmer")])  # fmt: skip
    with pytest.raises(report.ReportError):
        draw("story", tmp_path)


def test_the_bars_of_the_museum_fill_100_percent(folder):
    figure = draw("museum", folder)
    best, others, rivals = (with_mark(figure, mark) for mark in ("best", "others", "rivals"))
    assert [bar.get_width() for bar in best] == pytest.approx([1.0, 0.08, 0.03])
    assert [bar.get_width() for bar in rivals] == pytest.approx([0, 0.62, 0.7])
    for parts in zip(best, others, rivals):
        assert sum(bar.get_width() for bar in parts) == pytest.approx(1)
    assert "1 of 3 sets of famous numbers point to one short formula" in texts(figure)


def test_honest_and_need_draw_the_numbers_of_the_tables(folder):
    points = [dot.get_xydata()[0].tolist() for dot in with_mark(draw("honest", folder), "class")]
    assert points == [pytest.approx(p) for p in ([30, 50], [70, 50], [96, 100], [99.5, 100])]
    lines = with_mark(draw("need", folder), "errors")
    assert [line.get_ydata().tolist() for line in lines] == [[25, 75], [25, 75]]


def test_the_interval_of_a_share():
    """Values of Wilson's interval worked out by hand: 0 of 10 and 5 of 10."""
    assert figures.wilson(0, 10) == pytest.approx((0, 0.2775), abs=1e-4)
    assert figures.wilson(5, 10) == pytest.approx((0.2366, 0.7634), abs=1e-4)


def test_the_files(tmp_path, capsys):
    everything(tmp_path)
    assert figures.main(["--results", str(tmp_path)]) == 0
    for name in figures.FIGURES:
        with Image.open(tmp_path / "figures" / f"{name}.png") as picture:
            assert picture.width == 1600 and not picture.info.get("Software")
    (tmp_path / "need.csv").unlink()
    assert figures.main(["--results", str(tmp_path)]) == 1
    assert "need.csv is missing" in capsys.readouterr().err
    assert figures.main(["--results", str(tmp_path / "nothing")]) == 1
