"""Genetic programming, the method of my course notebook: formulas that evolve.

40 random formulas; the better ones are paired, they swap parts, some parts are replaced by random
ones, and the best two always stay. After 35 generations the best formula is the answer.

A tree is "x", a number, or (sign, left, right). `notebook(seed)` draws its random numbers in the
same order as the notebook, so seed 42 gives the notebook's own formula. `evolve` with OUR_SIGNS
has the signs and numbers of formulas.py, and leaves the unit free as the race does.
"""

import random
from dataclasses import dataclass

import numpy as np

from .formulas import SIGNS, apply

POPULATION, GENERATIONS, ELITE = 40, 35, 2
CROSSOVER, MUTATION, DEEPEST = 0.80, 0.25, 5
FAILED = 1e9  # the error of a formula that has no value somewhere


@dataclass(frozen=True)
class Signs:
    signs: str
    numbers: tuple
    safe: bool  # a / 0 is 1, as in the notebook


NOTEBOOK_SIGNS = Signs("+-*/", (-3, -2, -1, 1, 2, 3), True)
OUR_SIGNS = Signs(SIGNS, (1, 2, 3, 4), False)


@dataclass(frozen=True)
class Winner:
    formula: str
    tree: object
    error: float
    history: tuple  # the best error of every generation
    looked_at: int  # formulas whose error was worked out


def text(tree, outer=True):
    if not isinstance(tree, tuple):
        return str(tree)
    sign, left, right = tree
    inner = f"{text(left, False)} {sign} {text(right, False)}"
    return inner if outer else f"({inner})"


def values(tree, x, safe=False):
    if not isinstance(tree, tuple):
        return x if tree == "x" else np.full_like(x, float(tree))
    sign, left, right = tree[0], values(tree[1], x, safe), values(tree[2], x, safe)
    with np.errstate(all="ignore"):
        if sign == "/" and safe:
            return np.where(np.abs(right) > 1e-6, left / right, 1.0)
        return apply(SIGNS.index(sign), left, right)


def squared_error(tree, x, y, signs):
    """The notebook's error: the mean of the squared differences."""
    with np.errstate(all="ignore"):
        error = float(np.mean((y - values(tree, x, signs.safe)) ** 2))
    return error if np.isfinite(error) else FAILED


def free_unit_error(tree, x, y, signs):
    """The race's error: the variance of ln|y / formula|, so that the unit does not matter."""
    with np.errstate(all="ignore"):
        ratio = y / values(tree, x, signs.safe)
        if not (np.all(ratio > 0) or np.all(ratio < 0)):
            return FAILED
        error = float(np.var(np.log(np.abs(ratio))))
    return error if np.isfinite(error) else FAILED


def _depth(tree):
    return 1 + max(_depth(tree[1]), _depth(tree[2])) if isinstance(tree, tuple) else 0


def _paths(tree, here=()):
    """Where the parts of a tree are: () is the whole, (1, 2) the right part of the left part."""
    yield here
    if isinstance(tree, tuple):
        yield from _paths(tree[1], (*here, 1))
        yield from _paths(tree[2], (*here, 2))


def _part(tree, path):
    for side in path:
        tree = tree[side]
    return tree


def _replaced(tree, path, new):
    if not path:
        return new
    side, *rest = path
    part = _replaced(tree[side], rest, new)
    return (tree[0], part, tree[2]) if side == 1 else (tree[0], tree[1], part)


class _Breeder:
    """Everything that needs random numbers."""

    def __init__(self, seed, signs):
        self.random, self.signs = random.Random(seed), signs

    def tree(self, deepest, grow, depth=0):
        r = self.random
        if depth == deepest or (grow and depth > 0 and r.random() < 0.35):
            return "x" if r.random() < 0.5 else r.choice(self.signs.numbers)
        sign = r.choice(self.signs.signs)
        left = self.tree(deepest, grow, depth + 1)
        return (sign, left, self.tree(deepest, grow, depth + 1))

    def start(self):
        """Trees of depth 2 or 3, every second one full."""
        return [self.tree(self.random.choice([2, 3]), i % 2 == 1) for i in range(POPULATION)]

    def spot(self, tree):
        """Any part but the whole, if there is one."""
        paths = list(_paths(tree))
        return self.random.choice(paths[1:] or paths)

    def crossover(self, a, b):
        p, q = self.spot(a), self.spot(b)
        return _replaced(a, p, _part(b, q)), _replaced(b, q, _part(a, p))

    def mutate(self, tree):
        path = self.spot(tree)
        old = new = _part(tree, path)
        while new == old:
            new = self.tree(2, grow=True)
        return _replaced(tree, path, new)

    def pick(self, scored):
        """The best of four random ones: (error, tree)."""
        return min(self.random.sample(scored, 4), key=lambda pair: pair[0])


def _generation(breeder, scored):
    r = breeder.random
    following = [tree for _, tree in scored[:ELITE]]
    while len(following) < POPULATION:
        a, b = breeder.pick(scored)[1], breeder.pick(scored)[1]
        if r.random() < CROSSOVER:
            a, b = breeder.crossover(a, b)
        if r.random() < MUTATION:
            a = breeder.mutate(a)
        if r.random() < MUTATION:
            b = breeder.mutate(b)
        following += [tree for tree in (a, b) if _depth(tree) <= DEEPEST]
    return following[:POPULATION]


def _run(breeder, trees, score):
    history = []
    for generation in range(GENERATIONS + 1):
        scored = sorted(((score(tree), tree) for tree in trees), key=lambda pair: pair[0])
        history.append(scored[0][0])
        if generation < GENERATIONS:
            trees = _generation(breeder, scored)
    error, best = scored[0]
    return Winner(text(best), best, error, tuple(history), POPULATION * len(history))


def evolve(x, y, seed, signs=OUR_SIGNS, error=free_unit_error):
    """One run. The best formula for y at x."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    breeder = _Breeder(seed, signs)
    return _run(breeder, breeder.start(), lambda tree: error(tree, x, y, signs))


def notebook_task():
    """x and y of the notebook: x^3 + x^2 + x at 50 places."""
    x = np.linspace(-2.0, 2.0, 50)
    return x, x**3 + x**2 + x


def notebook(seed):
    """The notebook's run with this seed. Before the evolution, the notebook shows its steps on two
    parents. They change nothing later, but they use up random numbers, so they are done here."""
    x, y = notebook_task()

    def score(tree):
        return squared_error(tree, x, y, NOTEBOOK_SIGNS)

    breeder = _Breeder(seed, NOTEBOOK_SIGNS)
    trees = breeder.start()
    numbered = [(score(tree), k) for k, tree in enumerate(trees)]
    first = breeder.pick(numbered)[1]
    second = breeder.pick(numbered)[1]
    while second == first:
        second = breeder.pick(numbered)[1]
    child, _ = breeder.crossover(trees[first], trees[second])
    breeder.mutate(child)
    return _run(breeder, trees, score)
