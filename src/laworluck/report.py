"""What the command prints."""

import numpy as np

from .race import LAW, NO_FORMULA

SMALL = 0.01  # rivals below this share are not listed


def show(value):
    """Four digits that count: 30,820  4.735  0.0002451"""
    value = float(value)
    if value == 0 or not np.isfinite(value):
        return f"{value:g}"
    if abs(value) >= 1e7 or abs(value) < 1e-4:
        return f"{value:.3e}"
    digits = 3 - int(f"{abs(value):.3e}".split("e")[1])
    return f"{round(value, digits):,.{max(digits, 0)}f}"


def percent(share):
    """Never 100% or 0% for something that is neither."""
    if share >= 0.9995:
        return "over 99.9%"
    return "under 0.1%" if share < 0.0005 else f"{100 * share:.1f}%"


def verdict_lines(verdict):
    count, best = len(verdict.race.formulas), verdict.top(1)[0]
    if verdict.verdict == LAW:
        return [
            f"LAW: {equation(best)} has {percent(best.share)} of all.",
            f"It stands out among {count:,} formulas. That is no proof.",
        ]
    if verdict.verdict == NO_FORMULA:
        return ["NO SHORT FORMULA: a curve with a free number explains them better."]
    return ["UNDECIDED: several candidates explain the numbers about as well."]


def equation(row):
    """y = 3,646 * (x / (x - (4 / x)))"""
    name = f"({row.name})" if " " in row.name else row.name
    return f"y = {show(row.unit)} * {name}"


def candidate_lines(verdict, many):
    """The best formulas, and every rival that counts."""
    rows = [("Share", "Typical error", "Candidate")]
    for row in verdict.top(many):
        rows.append((percent(row.share), percent(row.error), equation(row)))
    rest = float(verdict.shares.sum()) - sum(row.share for row in verdict.top(many))
    if many and rest >= SMALL:
        rows.append((percent(rest), "", "all other formulas together"))
    for rival, share in sorted(zip(verdict.race.rivals, verdict.rivals), key=lambda pair: -pair[1]):
        if share >= SMALL:
            rows.append((percent(share), "", rival.name))
    return [f"{share:>10}  {error:>13}  {name}" for share, error, name in rows]


def forecast_lines(verdict, new):
    """One line for each x that has a forecast."""
    f = verdict.forecast(new)
    lines = []
    for x, low, middle, high, without in zip(new, *f):
        text = f"x = {x:g}: {show(middle)} (90% of the forecasts: {show(low)} to {show(high)})"
        if without >= SMALL:
            text += f"; {percent(without)} of the candidates have no value there"
        lines.append(text)
    return lines


def judged_lines(verdict, many):
    n, tried = verdict.race.n, verdict.race.formulas.tried
    return [
        f"{n} numbers. {tried:,} formulas tried, {len(verdict.race.formulas):,} different shapes.",
        "",
        *verdict_lines(verdict),
        "",
        *candidate_lines(verdict, many),
    ]


def museum_lines(exhibits):
    width = max(len(exhibit.key) for exhibit in exhibits)
    lines = [f"{e.key:<{width}}  {e.year}  {e.name} ({len(e.x)} numbers)" for e in exhibits]
    return ["The museum: famous numbers from the history of science.", "", *lines, ""] + [
        "To see one: law-or-luck museum balmer"
    ]


def later_lines(exhibit, verdict):
    """The later numbers beside the forecast."""
    if not exhibit.later:
        return []
    f = verdict.forecast([later.x for later in exhibit.later])
    lines, inside = [], 0
    for later, low, middle, high in zip(exhibit.later, f.low, f.middle, f.high):
        hit = low <= later.y <= high
        inside += hit
        lines.append(
            f"  {later.year}, {later.who}: x = {later.x:g}, y = {show(later.y)}. "
            f"Forecast {show(middle)} ({show(low)} to {show(high)}): "
            f"{'inside' if hit else 'OUTSIDE'}, {percent(abs(later.y / middle - 1))} off"
        )
    count = len(exhibit.later)
    return ["", f"What came later: {inside} of {count} inside the 90% range.", *lines]


def exhibit_lines(exhibit, verdict, many):
    return [
        f"{exhibit.name}, {exhibit.year}",
        f"x: {exhibit.x_name}; y: {exhibit.y_name}",
        "",
        *judged_lines(verdict, many),
        *later_lines(exhibit, verdict),
        "",
        exhibit.note,
        f"Source: {exhibit.source}",
    ]
