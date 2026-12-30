"""Two columns of numbers from a CSV file."""

import csv
import math

import numpy as np

from .race import MOST_NUMBERS, Problem


def _rows(path):
    """(number of the line, cells) of every line that is not empty."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as file:
            lines = csv.reader(file)
            return [(lines.line_num, [c.strip() for c in row]) for row in lines if any(row)]
    except OSError as error:
        raise Problem(f"cannot read '{path}': {error.strerror}") from None
    except UnicodeDecodeError:
        raise Problem(f"'{path}' is not a text file in UTF-8") from None
    except csv.Error as error:
        raise Problem(f"'{path}' is not a CSV file: {error}") from None


def number(text):
    """The number, or None. "1e5" is one; "nan", "inf" and "1_000" are not."""
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) and "_" not in text else None


def _place(wanted, header, default):
    """Which column is meant: by its title, or the first and the second."""
    if wanted is None:
        return default
    if header is None:
        raise Problem(f"there is no line with titles, so no column '{wanted}'")
    if header.count(wanted) != 1:
        problem = "more than one column" if wanted in header else "no column"
        raise Problem(f"there is {problem} '{wanted}'; the titles are: {', '.join(header)}")
    return header.index(wanted)


def _cell(line, row, place, name):
    if place >= len(row) or not row[place]:
        raise Problem(f"line {line}: no value for {name}")
    value = number(row[place])
    if value is None:
        shown = " ".join(row[place].split())[:40]  # an open quote sign swallows whole lines
        raise Problem(f"line {line}: '{shown}' is not a number")
    return value


def read(path, x_column=None, y_column=None):
    """(x, y, how many numbers the file has). A long file gives an even sample of its lines."""
    rows = _rows(path)
    if not rows:
        raise Problem(f"'{path}' is empty")
    first = rows[0][1]
    if len(first) < 2:
        hint = "; put commas between the columns" if ";" in first[0] or "\t" in first[0] else ""
        raise Problem(f"line {rows[0][0]}: two columns are needed{hint}")
    header = first if all(number(cell) is None for cell in first) else None
    places = _place(x_column, header, 0), _place(y_column, header, 1)
    if places[0] == places[1]:
        raise Problem("x and y are the same column; name both, --x and --y")
    rows = rows[1:] if header else rows
    x, y = ([_cell(*row, place, name) for row in rows] for place, name in zip(places, "xy"))
    for (line, _), a, b in zip(rows, x, y):
        if a <= 0:
            raise Problem(f"line {line}: every x must be greater than 0")
        if b == 0 or (b > 0) != (y[0] > 0):
            raise Problem(f"line {line}: every y must be greater than 0, or every y less than 0")
    pick = np.unique(np.linspace(0, len(x) - 1, min(len(x), MOST_NUMBERS)).round().astype(int))
    order = np.argsort(x, kind="stable")[pick] if len(x) > MOST_NUMBERS else pick
    return np.array(x)[order], np.array(y)[order], len(x)
