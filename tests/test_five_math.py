"""Finite checks for the five-priority review. No asymptotic claim is tested here."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb, log, prod


def subsets(items, size):
    return sum(prod(t) for t in combinations(items, size))


def test_p21_information_lost_by_adding_independent_digits():
    k, Q = 10, 210
    primes = (31, 37, 41, 43, 47, 53)
    q = [k / (3 * p) for p in primes]
    masks = range(1 << len(primes))

    def entropy(mask):
        counts = Counter({0: 1})
        for i, p in enumerate(primes):
            if mask & (1 << i):
                m, step = p // (2 * k), pow(p, -1, Q)
                updated = Counter()
                for residue, mult in counts.items():
                    for digit in range(-m, m + 1):
                        updated[(residue + digit * step) % Q] += mult
                counts = updated
        total = sum(counts.values())
        return sum(v * log(total / v) / total for v in counts.values())

    f = [entropy(mask) for mask in masks]

    def gain(mask, i):
        return f[mask | (1 << i)] - f[mask]

    for m in masks:
        for n in masks:
            if (m & n) == m:
                for i in range(len(primes)):
                    assert gain(m, i) >= gain(n, i) - 1e-11
                    assert gain(n, i) >= -1e-11

    def mass(mask, t, skip=None):
        return prod(t * x if mask & (1 << i) else 1 - t * x for i, x in enumerate(q) if i != skip)

    def g(t):
        return sum(f[mask] * mass(mask, t) for mask in masks)

    def marginal(t):
        return sum(
            x * mass(mask, t, i) * gain(mask, i)
            for i, x in enumerate(q)
            for mask in masks
            if not mask & (1 << i)
        )

    for t in (0.1, 0.25, 0.5, 0.75, 0.9):
        assert abs((g(t + 1e-5) - g(t - 1e-5)) / 2e-5 - marginal(t)) < 1e-9
        assert t * marginal(t) <= g(1) <= t * marginal(0) + (1 - t) * marginal(t)


def test_p23_log_derivative_identity_with_arbitrary_hits():
    beta = [F(3, p - 3) for p in (11, 13, 17, 19, 23, 29, 31)]
    for h in range(1, len(beta) + 1):
        for hits in combinations(range(len(beta)), h):
            unhit = [b for i, b in enumerate(beta) if i not in hits]
            factors = [-1] * h + unhit
            a = [F(1)]
            for j in range(1, len(factors) + 1):
                loss = sum(
                    (a[j - 1 - i] + (a[j - 2 - i] if j - 2 >= i else 0))
                    * sum(b ** (i + 1) for b in unhit)
                    for i in range(j)
                )
                a.append(((h - j) * a[-1] - loss) / j)
                assert a[j] == (-1) ** j * sum(subsets(factors, n) for n in range(j + 1))


def test_p23_middle_interval_and_p20_rate():
    def rate(x):
        return 4 - x + x * log(x / 4)

    assert max(rate(1.7), rate(6.9)) < 0.86207
    assert 3 * log(4 / 3) > 0.86304

    def entropy(x):
        return -x * log(x) - (1 - x) * log(1 - x)

    a, t = 0.013169, 0.000023
    bound = (
        entropy(0.96)
        - a * entropy(t / a)
        - (1 - a) * entropy((0.96 - t) / (1 - a))
        + t * log(20737)
    )
    assert 0.04473439 < bound < 0.04473440
    assert bound < 0.0447360
    # Count marked choices directly with a padded hit set and multiple hits at one position.
    values = [0, 0, 0, 0, 9, 16, 0, 0]
    weights = [F((h - 9) ** 2 * (h - 16) ** 2 + 1, 20737) for h in values]
    for j in range(4):
        assert subsets(weights, 5) >= F(comb(3, j) * comb(5, 5 - j), 20737**j)


def test_p11_p15_pair_endpoints_and_open_cells():
    # The selected pair is constant between consecutive twentieth boundaries.
    for vi in range(1001, 2051):
        v = F(vi, 1000)
        j = min(10, int(10 * (v - F(19, 20))))
        for i in (j - 1, j):
            assert -1 <= i <= 10
            assert v - 1 <= F(3 + 2 * i, 20) <= F(19 + 2 * i, 20) <= v
