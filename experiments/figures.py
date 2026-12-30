"""The figures: results/figures/*.png, 1600 pixels wide, made to be shown at 800.

python experiments/figures.py [--results results]

Sizes below are pixels at 800 wide. Each figure function returns a matplotlib Figure.
"""

import argparse
import io
import sys
import textwrap
from pathlib import Path

import numpy as np
from matplotlib import style
from matplotlib.figure import Figure
from PIL import Image

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from laworluck.museum import BY_KEY  # noqa: E402
from laworluck.race import Race  # noqa: E402
from report import (  # noqa: E402
    PLACES,
    PROJECT,
    ReportError,
    found_share,
    free,
    grouped,
    in_range,
    last,
    read,
    said_and_right,
)

TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, LIGHT, ORANGE, SAND = "#1757ac", "#a9c4e8", "#c2410c", "#f3cdb9"
Z = 1.959964  # 95% of a normal distribution

WIDTH = 800
POINT = 0.72  # one pixel, in the points that matplotlib counts in (8 inches are 800 pixels)
STYLE = {"font.family": "DejaVu Sans", "font.size": 8, "text.color": TEXT}


# What all figures share.


def write(figure, x, y, text, **options):
    """Text at x pixels from the left and y pixels from the top."""
    height = 100 * figure.get_figheight()
    options = {"va": "center", "size": 8} | options
    figure.text(x / WIDTH, 1 - y / height, text, **options)


def new_figure(height, title, wrap=82):
    figure = Figure(figsize=(8, height / 100), dpi=200, facecolor="white")
    lines = textwrap.wrap(title, wrap)
    for n, line in enumerate(lines):
        write(figure, 12, 20 + 20 * n, line, size=10.5, weight="bold")
    return figure


def panel(figure, left, top, width, height):
    """Axes at a place given in pixels from the top left corner."""
    total = 100 * figure.get_figheight()
    return figure.add_axes(
        (left / WIDTH, 1 - (top + height) / total, width / WIDTH, height / total)
    )


def quiet(axes):
    """Only what is needed: no box, light lines."""
    for side in axes.spines.values():
        side.set_visible(False)
    axes.tick_params(length=0, labelsize=8, labelcolor=MUTED)
    axes.set_axisbelow(True)


def wilson(part, count):
    """The 95% interval of a share."""
    share, z = part / count, Z**2 / count
    middle = (share + z / 2) / (1 + z)
    reach = Z / (1 + z) * np.sqrt(share * (1 - share) / count + z / (4 * count))
    return middle - reach, middle + reach


# The story: two formulas that fitted, and what came later.


STORIES = {
    "titius": "1766, the planets: undecided. Uranus, Ceres and Neptune lie in a wide range.",
    "balmer": "1885, the colours of hydrogen: a law. Five later lines lie on the curve.",
}


def draw_story(axes, key, rows):
    """The forecast is worked out again here; the names and the later numbers are in the files."""
    one = BY_KEY[key]
    everywhere = [*one.x, *(row["x"] for row in rows)]
    places = np.linspace(min(everywhere), max(everywhere) + 0.3, 80)
    f = Race(one.x).judge(one.y).forecast(places)
    axes.fill_between(places, f.low, f.high, color=LIGHT, lw=0, alpha=0.6)
    axes.plot(places, f.middle, color=BLUE, lw=1.6 * POINT)
    dot = {"s": 34 * POINT, "zorder": 3}
    axes.scatter(one.x, one.y, color=TEXT, edgecolors="white", linewidths=0.8, **dot, gid="known")
    later = [(row["x"], row["true"]) for row in rows]
    axes.scatter(*zip(*later), facecolors="white", edgecolors=ORANGE, linewidths=1.6, **dot,
                 gid="later")  # fmt: skip
    quiet(axes)
    axes.grid(axis="y", color=GRID, lw=0.6)
    axes.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    axes.set_xticks(range(int(min(everywhere)), int(max(everywhere)) + 1))


def story_figure(folder):
    later = grouped(read(folder, "museum_later"), "exhibit")
    verdicts = last(read(folder, "museum"))
    if (verdicts["titius"]["verdict"], verdicts["balmer"]["verdict"]) != ("undecided", "law"):
        raise ReportError("story.png: the verdicts are not those of its titles")
    figure = new_figure(380, "Both formulas fitted. Only one could be told from luck.")
    for (key, title), left in zip(STORIES.items(), (62, 462)):
        axes = panel(figure, left, 96, 322, 214)
        draw_story(axes, key, later[key])
        for n, line in enumerate(textwrap.wrap(title, 52)):
            write(figure, left - 50, 54 + 15 * n, line)
        write(figure, left + 322, 338, BY_KEY[key].x_name, ha="right", color=MUTED)
    axes = figure.axes[0]
    axes.set_ylim(0, 7500)
    for row, name, shift in zip(later["titius"], ("Uranus", "Ceres", "Neptune"),
                                ((-8, 8), (-4, 12), (-8, 8))):  # fmt: skip
        axes.annotate(name, (row["x"], row["true"]), shift, textcoords="offset points",
                      ha="right", size=8)  # fmt: skip
    figure.axes[1].set_ylim(3500, 6900)
    write(figure, 12, 364, "Black: known then. Rings: found later. Blue: the middle and the 90% "
          "range of the forecast. Distances in million km, colours as wavelengths.", color=MUTED,
          size=7.5)  # fmt: skip
    return figure


# The museum: who explains the numbers?


def museum_figure(folder):
    rows = last(read(folder, "museum"))
    order = sorted(rows, key=lambda key: -rows[key]["share"])
    laws = sum(rows[key]["verdict"] == "law" for key in rows)
    title = f"{laws} of {len(rows)} sets of famous numbers point to one short formula"
    height, step, top = 96 + 32 * len(rows) + 26, 32, 84
    figure = new_figure(height, title)
    axes = panel(figure, 262, top, 430, step * len(rows))
    axes.set(xlim=(0, 1), ylim=(len(rows) - 0.5, -0.5))
    axes.set_axis_off()
    for n, key in enumerate(order):
        row, one, start = rows[key], BY_KEY[key], 0
        others = max(1 - row["share"] - free(row), 0)
        for share, colour, name in ((row["share"], BLUE, "best"), (others, LIGHT, "others"),
                                    (free(row), ORANGE, "rivals")):  # fmt: skip
            axes.barh(n, share, 0.56, start, color=colour, edgecolor="white", lw=0.6, gid=name)
            start += share
        y = top + step * (n + 0.5)
        write(figure, 252, y, f"{one.name}, {one.year}", ha="right")
        write(figure, 702, y, row["verdict"], weight="bold" if row["verdict"] == "law" else None)
    for x, name, colour in ((262, "the best formula", BLUE), (392, "all other formulas", MUTED),
                            (692, "curves with a free number", ORANGE)):  # fmt: skip
        write(figure, x, top - 14, name, color=colour, ha="right" if x > 600 else "left",
              weight="bold")  # fmt: skip
    write(figure, 12, height - 14, "Each bar is 100%. A law: one formula has at least 90%.",
          color=MUTED)  # fmt: skip
    return figure


# Honest: what is said against what is true.


def honest_figure(folder):
    rows = read(folder, "honest")
    figure = new_figure(372, "When the program is sure, it is right about as often as it says")
    axes = panel(figure, 60, 62, 330, 250)
    axes.plot([0, 100], [0, 100], color=GRID, lw=1.5)
    for _, cases, said, right in said_and_right(rows):
        low, high = wilson(right, cases)
        axes.plot([100 * said] * 2, [100 * low, 100 * high], color=BLUE, lw=1.6)
        axes.plot(100 * said, 100 * right / cases, "o", color=BLUE, ms=5, gid="class")
    axes.set(xlim=(0, 104), ylim=(0, 104), xticks=range(0, 101, 25), yticks=range(0, 101, 25))
    axes.xaxis.set_major_formatter("{x:.0f}%")
    axes.yaxis.set_major_formatter("{x:.0f}%")
    axes.text(40, 47, "said = right", rotation=36, color=MUTED, size=8, ha="center")
    quiet(axes)
    write(figure, 60, 50, "how often the best formula is right", color=MUTED)
    write(figure, 390, 340, "share that the program gives it", ha="right", color=MUTED)
    other = panel(figure, 590, 92, 190, 190)
    for n, (key, name) in enumerate(PLACES.items()):
        inside, known = in_range(rows, key)
        low, high = wilson(inside, known)
        other.plot([100 * low, 100 * high], [n, n], color=BLUE, lw=1.6)
        other.plot(100 * inside / known, n, "o", color=BLUE, ms=5, gid="range")
        write(figure, 580, 92 + 190 * (n + 0.5) / 3, name.replace("the largest x", "the largest"),
              ha="right")  # fmt: skip
    other.axvline(90, color=GRID, lw=1.5, zorder=0)
    other.set(xlim=(80, 100), ylim=(2.5, -0.5), yticks=[], xticks=(80, 90, 100))
    other.xaxis.set_major_formatter("{x:.0f}%")
    quiet(other)
    write(figure, 780, 50, "later numbers inside the 90% range", ha="right", color=MUTED)
    write(figure, 12, 360, f"{len(rows):,} made-up sets of numbers, drawn as the program assumes "
          "them. Lines: 95% intervals.", color=MUTED)  # fmt: skip
    return figure


# What it needs.


def need_figure(folder):
    rows = read(folder, "need")
    counts, noises = (list(grouped(rows, key)) for key in ("n", "noise"))
    figure = new_figure(330, "Exact numbers help more than many numbers")
    axes = panel(figure, 60, 58, 560, 212)
    ends = []
    for noise, shade in zip(noises, (BLUE, "#3f77c0", "#7ba3d6", "#d98a63", ORANGE)):
        shares = [100 * found_share(rows, n=n, noise=noise) for n in counts]
        axes.plot(range(len(counts)), shares, "-o", color=shade, lw=1.8, ms=4, gid="errors")
        ends.append((shares[-1], f"errors of {100 * noise:g}%"))
    axes.set(ylim=(0, 104), xticks=range(len(counts)), xticklabels=counts, yticks=range(0, 101, 25))
    axes.yaxis.set_major_formatter("{x:.0f}%")
    quiet(axes)
    axes.grid(axis="y", color=GRID, lw=0.6)
    last_y = -100
    for share, name in ends:  # the most exact first, so from the top down
        y = max(58 + 212 * (1 - share / 104), last_y + 13)
        write(figure, 616, y, name)
        last_y = y
    write(figure, 60, 46, "how often a true short formula is found", color=MUTED)
    write(figure, 594, 298, "how many numbers", ha="right", color=MUTED)
    write(figure, 12, 318, f"{len(rows):,} made-up sets of numbers, from formulas of length 2 to "
          "5.", color=MUTED)  # fmt: skip
    return figure


FIGURES = {
    "story": story_figure,
    "museum": museum_figure,
    "honest": honest_figure,
    "need": need_figure,
}


def png(figure):
    """The bytes of the picture. 256 colours keep it small; no dates or versions are stored."""
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png")
    picture = Image.open(buffer).convert("RGB").quantize(256, dither=Image.Dither.NONE)
    small = io.BytesIO()
    picture.save(small, format="png", optimize=True)
    return small.getvalue()


def main(argv=None):
    """Exit code 0; 1 if a figure could not be made (the others are written)."""
    parser = argparse.ArgumentParser(description="Figures from the CSV files of the experiments.")
    parser.add_argument("--results", type=Path, default=PROJECT / "results")
    args = parser.parse_args(argv)
    if not args.results.is_dir():
        print(f"there is no folder {args.results.name}", file=sys.stderr)
        return 1
    (args.results / "figures").mkdir(exist_ok=True)
    failed = False
    for name, draw in FIGURES.items():
        try:
            with style.context(["default", STYLE]):
                picture = png(draw(args.results))
        except ReportError as error:
            print(error, file=sys.stderr)
            failed = True
            continue
        (args.results / "figures" / f"{name}.png").write_bytes(picture)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
