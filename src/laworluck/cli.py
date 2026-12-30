"""The command line: law-or-luck numbers.csv ..., or law-or-luck museum [NAME]."""

import argparse
import os
import sys

from .formulas import formulas
from .museum import BY_KEY, MUSEUM
from .race import MOST_NUMBERS, Problem, Race
from .read import number, read
from .report import exhibit_lines, forecast_lines, judged_lines, museum_lines

LONGEST = 5  # length 6 needs gigabytes


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem(f"{message} (see --help)")


def _options(parser):
    parser.add_argument("--show", type=int, default=5, help="formulas in the list (default 5)")
    parser.add_argument(
        "--length", type=int, default=LONGEST, help=f"longest formula, 1 to {LONGEST} (default)"
    )


def _file_parser():
    parser = _Parser(
        prog="law-or-luck",
        description="A formula fits my numbers. Is it a law, or luck?",
        epilog="Famous numbers to try: law-or-luck museum",
        allow_abbrev=False,
    )
    parser.add_argument("file", help="CSV file with x in the first column and y in the second")
    parser.add_argument("--x", metavar="COLUMN", help="title of the column with x")
    parser.add_argument("--y", metavar="COLUMN", help="title of the column with y")
    parser.add_argument("--at", metavar="19.2,30.1", help="forecast y at these x")
    _options(parser)
    return parser


def _museum_parser():
    parser = _Parser(
        prog="law-or-luck museum",
        description="What the program says of famous numbers, and what came later.",
        allow_abbrev=False,
    )
    parser.add_argument("name", nargs="?", help="one of the museum (default: list them)")
    _options(parser)
    return parser


def _places(text):
    if text is None:
        return []
    places = [number(part.strip()) for part in text.split(",")]
    if any(place is None or place <= 0 for place in places):
        raise Problem("--at needs numbers greater than 0, with commas between them")
    return places


def _race(x, args):
    if not 1 <= args.length <= LONGEST:
        raise Problem(f"--length must be from 1 to {LONGEST}")
    if args.show < 0:
        raise Problem("--show must be 0 or more")
    return Race(x, formulas(args.length))


def _run_file(args):
    places = _places(args.at)
    x, y, lines = read(args.file, args.x, args.y)
    verdict = _race(x, args).judge(y)
    if lines > len(x):
        print(f"The file has {lines:,} numbers. Used is an even sample of {MOST_NUMBERS}.")
    print("\n".join(judged_lines(verdict, args.show)))
    if places:
        print("\n" + "\n".join(forecast_lines(verdict, places)))


def _run_museum(args):
    if args.name is None:
        print("\n".join(museum_lines(MUSEUM)))
        return
    if args.name not in BY_KEY:
        raise Problem(f"the museum has no '{args.name}'; it has: {', '.join(BY_KEY)}")
    exhibit = BY_KEY[args.name]
    verdict = _race(exhibit.x, args).judge(exhibit.y)
    print("\n".join(exhibit_lines(exhibit, verdict, args.show)))


def _prepare(stream):
    """A file or a pipe gets UTF-8; a console keeps its letters, with "?" for those it lacks."""
    if not stream.isatty() and not os.environ.get("PYTHONIOENCODING"):
        stream.reconfigure(encoding="utf-8", errors="replace")
    else:
        stream.reconfigure(errors="replace")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    for stream in (sys.stdout, sys.stderr):
        _prepare(stream)
    try:
        if argv[:1] == ["museum"]:
            _run_museum(_museum_parser().parse_args(argv[1:]))
        else:
            _run_file(_file_parser().parse_args(argv))
        sys.stdout.flush()
    except Problem as problem:
        print(f"law-or-luck: {problem}", file=sys.stderr)
        return 2
    except MemoryError:
        print("law-or-luck: not enough memory: use --length 4", file=sys.stderr)
        return 2
    except KeyboardInterrupt:  # Ctrl+C
        print("Stopped.", file=sys.stderr)
        return 130
    except OSError:
        # Whoever reads the output has left, for example "| head". What is still to be written
        # goes nowhere, else Python complains again at the end.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    return 0
