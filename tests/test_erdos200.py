"""Finite checks for the Erdős 200 partial arguments, independent of asymptotics."""

from fractions import Fraction as F
from itertools import product
from math import prod


def test_periodic_measure():
    primes = (3, 5, 7, 11)
    rho = (F(2, 3), F(1, 5), F(3, 7), F(10, 11))
    t = tuple(F(1, p) for p in primes)
    tilted = tuple((1 - u) * r for u, r in zip(t, rho, strict=True))
    level = 35
    masks = [
        [i for i in range(4) if mask >> i & 1]
        for mask in range(16)
        if prod(p for i, p in enumerate(primes) if mask >> i & 1) <= level
    ]

    def mass(x, rates):
        return prod(r if b else 1 - r for b, r in zip(x, rates, strict=True))

    # Rational bound using the unrelaxed product in the kernel estimate.
    delta = 1 / (
        level
        * prod(
            (1 + u * r / (1 - r)) * (1 + u * v / (1 - v))
            for u, r, v in zip(t, rho, tilted, strict=True)
        )
    )
    weights = {}
    for x in product((0, 1), repeat=4):
        kernel = sum(prod((tilted[i] - x[i]) / (1 - tilted[i]) for i in subset) for subset in masks)
        weights[x] = mass(x, rho) + delta * (int(not any(x)) - mass(x, tilted) * kernel)
    assert min(weights.values()) >= 0
    assert weights[0, 0, 0, 0] >= delta
    for subset in masks:
        assert sum(w for x, w in weights.items() if all(x[i] for i in subset)) == prod(
            rho[i] for i in subset
        )


def test_rough_progression_indicators():
    for k, d in [(4, 6), (6, 30), (9, 210)]:
        for p in (11, 13, 17, 19, 23):
            bad = {-i * d % p for i in range(1, k + 1)}
            assert len(bad) == k
            for t in range(p):
                inverse = pow(t, -1, p) if t else 0
                assert (inverse in bad) == any((1 + i * d * t) % p == 0 for i in range(1, k + 1))
