"""The rivals against closed formulas, plain sums and the textbook."""

from math import lgamma, log, pi

import numpy as np
import pytest
from scipy.stats import multivariate_t
from scipy.stats import t as student

from laworluck.rivals import LENGTHS, NAMES, SIZES, Smooth, _line, log_mean, rivals


def numbers(n, seed=0, noise=0.03):
    rng = np.random.default_rng(seed)
    x = np.sort(rng.uniform(1, 9, n))
    z = np.log(3 * x + 2) + noise * rng.normal(size=n)
    return x, z - z.mean()


def closed(z, t, most):
    """The mean of S(b) ^ (-(n - 1) / 2) for ln y = c + b t with b from -most to most: S is a
    parabola in b, so the integral is one of a t density, cut off at the borders."""
    u, v = t - t.mean(), len(z) - 1
    M, b = u @ u, (u @ z) / (u @ u)
    S = z @ z - b * b * M
    scale = np.sqrt(S / M / (v - 1))
    inside = student.cdf((most - b) / scale, v - 1) - student.cdf((-most - b) / scale, v - 1)
    whole = -(v - 1) / 2 * log(S) + 0.5 * log(pi) + lgamma((v - 1) / 2) - lgamma(v / 2)
    return whole - 0.5 * log(M) - log(2 * most) + log(inside)


@pytest.mark.parametrize("n, noise", [(3, 0.03), (6, 0.03), (9, 1e-4), (25, 0.2)])
def test_power_and_growth_against_the_closed_integral(n, noise):
    x, z = numbers(n, noise=noise)
    power, growth, *_ = rivals(x)
    assert power.weight(z) == pytest.approx(closed(z, np.log(x), 6), abs=1e-3)
    part = (x - x.min()) / np.ptp(x)
    assert growth.weight(z) == pytest.approx(closed(z, part, growth.most(z)), abs=1e-3)


@pytest.mark.parametrize("n", [4, 9])
@pytest.mark.parametrize("which", range(4))
def test_the_mean_against_a_plain_sum(n, which):
    x, z = numbers(n, seed=n)
    rival = rivals(x)[which]
    g = np.linspace(-rival.most(z), rival.most(z), 400_001)
    logs = [-(n - 1) / 2 * np.log(rival._errors(part, z)[0]) for part in np.array_split(g, 40)]
    assert rival.weight(z) == pytest.approx(log_mean(np.concatenate(logs)), abs=1e-3)


def test_names_and_order():
    assert tuple(rival.name for rival in rivals(np.array([1.0, 2, 3]))) == NAMES


def test_the_range_grows_with_the_numbers():
    growth = rivals(np.array([1.0, 2, 3]))[1]
    assert growth.most(np.array([0, 0.1, -0.1])) == log(1000)
    assert growth.most(np.array([-10.0, 0, 10])) == 40
    assert growth.most(np.array([-500.0, 0, 500])) == 600


def test_the_curves():
    x = np.array([2.0, 4, 6])
    power, growth, line, hyperbola, _ = rivals(x)
    g = np.array([[1.5], [-2.0]])
    assert np.allclose(power.curve(g, x), g * np.log(x))
    assert np.allclose(growth.curve(g, x), g * [0, 0.5, 1])
    # a line from 1 to e^g: in the middle it is half way; a hyperbola is 1 / a line
    assert np.allclose(np.exp(line.curve(g, x)), np.hstack([g**0, (1 + np.exp(g)) / 2, np.exp(g)]))
    assert np.allclose(1 / np.exp(hyperbola.curve(g, x)), np.exp(line.curve(-g, x)))


def test_a_line_below_zero_has_no_value():
    line, hyperbola = rivals(np.array([1.0, 2, 3]))[2:4]
    falling = np.array([[log(0.5)]])  # 1 at x = 1 and 1/2 at x = 3: 0 at x = 5
    assert np.isnan(line.curve(falling, np.array([5.5, 6.0]))).all()
    assert line.curve(falling, np.array([4.0]))[0, 0] == pytest.approx(log(0.25))
    assert np.isnan(hyperbola.curve(-falling, np.array([6.0]))).all()


@pytest.mark.parametrize("g", [-50.0, 50.0, -600.0, 600.0])
def test_steep_lines_lose_no_digits(g):
    s = np.linspace(0, 1, 7)
    value = _line(np.array([[g]]), s)[0]
    assert np.all(np.isfinite(value))
    assert value[0] == pytest.approx(0, abs=1e-9)
    assert value[-1] == pytest.approx(g)
    # ln(1 - s + s e^g), with big numbers by hand
    assert value[3] == pytest.approx(np.logaddexp(log(0.5), log(0.5) + g))


def covariance(x, kind, size, new=()):
    """The textbook's matrix for the numbers and the new places, errors of size 1."""
    t = np.concatenate([x, new])
    if kind >= len(LENGTHS):
        t = np.log(t)
    t = t / np.ptp(t[: len(x)])
    gap = (t[:, None] - t[None, :]) / LENGTHS[kind % len(LENGTHS)]
    return SIZES[size] ** 2 * np.exp(-(gap**2) / 2) + np.eye(len(t))


@pytest.mark.parametrize("n", [3, 6])
def test_the_smooth_curve_against_a_multivariate_t(n):
    """With the constant c and the size s of the errors averaged over (1/s), the numbers without
    their constant follow a multivariate Cauchy-like law: compare ratios of densities."""
    x, z = numbers(n, seed=3)
    _, other = numbers(n, seed=8, noise=0.5)
    smooth = Smooth(x)
    take = np.eye(n)[1:] - np.eye(n)[0]  # differences to the first number hold no constant
    for kind, size in ((0, 2), (4, 7), (8, 4), (11, 9)):
        K = take @ covariance(x, kind, size) @ take.T
        # integrating s out gives (q ^ -((n - 1) / 2)): the limit of a t with 0 degrees of freedom
        ours = smooth._fits(z)[0][kind, size] - smooth._fits(other)[0][kind, size]
        q = [(take @ v) @ np.linalg.solve(K, take @ v) for v in (z, other)]
        assert ours == pytest.approx(-(n - 1) / 2 * (log(q[0]) - log(q[1])), rel=1e-6)
        # and the part in front, from scipy with very few degrees of freedom
        free = 1e-6
        z1 = 1000 * (take @ z)  # large numbers: the 1 in (1 + q / df) must not count
        t = multivariate_t(shape=K, df=free).logpdf(z1)
        same = multivariate_t(shape=take @ take.T, df=free).logpdf(z1)
        flat = -(n - 1) / 2 * log((take @ z) @ np.linalg.solve(take @ take.T, take @ z))
        assert smooth._fits(z)[0][kind, size] - flat == pytest.approx(t - same, abs=1e-4)


def test_the_forecast_of_the_smooth_curve_against_the_textbook():
    x, z = numbers(6, seed=5)
    new = np.array([4.4, 11.0])
    smooth = Smooth(x)
    logs = smooth._fits(z)[0]
    share = np.exp(logs - logs.max())
    share /= share.sum()
    weights, places, widths = smooth.forecast(z, new)
    kinds, sizes = np.nonzero(share > 1e-7)
    assert weights.sum() == pytest.approx(1)
    n, one = len(x), np.ones(len(x))
    for row in range(0, len(kinds), 7):
        big = covariance(x, kinds[row], sizes[row], new)
        K, k = big[:n, :n], big[:n, n:]
        c = (one @ np.linalg.solve(K, z)) / (one @ np.linalg.solve(K, one))
        S = (z - c) @ np.linalg.solve(K, z - c)
        middle = c + k.T @ np.linalg.solve(K, z - c)
        spread = np.diag(big[n:, n:]) - np.einsum("ij,ij->j", k, np.linalg.solve(K, k))
        spread = spread + (1 - k.T @ np.linalg.solve(K, one)) ** 2 / (one @ np.linalg.solve(K, one))
        assert np.allclose(places[row], middle, atol=1e-7)
        assert np.allclose(widths[row], np.sqrt(S / (n - 1) * spread), rtol=1e-5)


@pytest.mark.parametrize("which", range(4))
def test_the_forecast_of_one_number(which):
    """Exact numbers from the curve itself: the forecast lies on the curve, and is narrow."""
    x = np.linspace(1, 5, 9)
    rival = rivals(x)[which]
    g = np.array([[0.8]])
    truth = rival.curve(g, np.concatenate([x, [6.0]]))[0]
    noise = 1e-4 * np.random.default_rng(1).normal(size=9)
    z = truth[:9] + noise
    centre = z.mean()
    weights, places, widths = rival.forecast(z - centre, np.array([6.0]))
    assert weights.sum() == pytest.approx(1)
    assert np.all(np.diff(rival._places(z - centre)[0]) > 0)
    assert weights @ places[:, 0] + centre == pytest.approx(truth[-1], abs=5e-4)
    assert np.all(widths > 0) and weights @ widths[:, 0] < 3e-4
    assert rival.best_number(z - centre) == pytest.approx(0.8, abs=2e-3)
    # The width is the size of the errors, a little larger because the unit is not known either.
    best = rival.curve(np.array([[rival.best_number(z - centre)]]), x)[0]
    size = np.std(z - best, ddof=1)
    assert widths.min() == pytest.approx(size * np.sqrt(1 + 1 / 9), rel=1e-6)


def test_numbers_without_any_error_are_no_problem():
    x = np.arange(1.0, 26)
    for rival in rivals(x):
        assert np.isfinite(rival.weight(np.zeros(25)))
