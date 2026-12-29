"""Exact small instances of the arithmetic identities in erdos-200-rough-steps.md."""

from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import gcd, lcm, prod
from pathlib import Path

import pytest

from melvyna import erdos_program
from melvyna.theory import Theory


def test_theory_preserves_the_reviewed_scope(tmp_path):
    graph = Theory(tmp_path)
    try:
        erdos_program.seed(graph)
        (entry,) = [
            row
            for row in graph._records.values()
            if row["source"] == "docs/erdos-200-rough-steps.md"
        ]
        source = Path(__file__).resolve().parents[1] / entry["source"]
        raw = source.read_bytes().replace(b"\r\n", b"\n")
        assert sha256(raw).hexdigest() == entry["metadata"]["manuscript_sha256"]
        assert entry["status"] == "proposed" and entry["gap"]
    finally:
        graph.close()


def subsets(pool):
    return [set(a) for j in range(len(pool) + 1) for a in combinations(pool, j)]


@pytest.mark.parametrize("q", [1, 13, 13**2, 13 * 17])
def test_nonzero_frequency_divisor(q):
    # Includes s = 1, nonunits modulo d, and a nonsquarefree appended modulus.
    primes = (5, 7)
    r = prod(primes)
    for s in (1, 2, 3, 6, 12, 18, 36):
        for h in product(*(range(1, p) for p in primes)):
            u = sum(Fraction(a, p) for a, p in zip(h, primes, strict=True))
            theta = sum(Fraction(a * q * pow(s, -1, p), p) for a, p in zip(h, primes, strict=True))
            j = q * u - s * (theta - round(theta))
            value = r * (q * u - j)
            assert j.denominator == value.denominator == 1
            assert value and value % s == 0 and all(value % p for p in primes)
            for i in range(3):
                for v in range(5):
                    t = q * v - i * s
                    assert (t + i * s) % q == 0
                    assert all(
                        (t * pow(s, -1, p)) % p == (q * v * pow(s, -1, p) - i) % p for p in primes
                    )


def test_weighted_boundary_and_orthogonality():
    k = 4
    for step in (6, 30, 42):
        primes = [p for p in (5, 7, 11, 13, 17) if step % p]
        beta = {p: Fraction(k, p) for p in primes}
        odds = {p: beta[p] / (1 - beta[p]) for p in primes}
        # Product cutoff is exactly a cutoff on the sum of log(p/k).
        down = [a for a in subsets(primes) if len(a) <= 2 and prod(a) <= 6 * k ** len(a)]
        z = sum(prod(odds[p] for p in a) for a in down)
        second = weighted = 0
        for hits in subsets(primes):
            prob = prod(beta[p] if p in hits else 1 - beta[p] for p in primes)
            f = sum(prod(-1 if p in hits else odds[p] for p in a) for a in down)
            assert (1 - len(hits)) * f**2 <= (not hits) * z**2 <= f**2
            second += prob * f**2
            weighted += prob * len(hits) * f**2
        assert second == z
        assert weighted == sum(
            beta[p] * prod(odds[r] for r in a)
            for a in down
            for p in primes
            if p not in a and a | {p} not in down
        )


def test_selberg_weights_with_truncated_support():
    sets = [a for a in subsets((5, 7, 11, 13)) if prod(a) <= 80]
    phi = {prod(a): prod(p - 1 for p in a) for a in sets}
    g = sum(Fraction(1, v) for v in phi.values())
    x = {prod(a): Fraction((-1) ** len(a), phi[prod(a)]) / g for a in sets}
    weights = {
        prod(a): prod(a) * sum((-1) ** len(b - a) * x[prod(b)] for b in sets if a <= b)
        for a in sets
    }
    assert weights[1] == 1
    assert all(abs(w) <= Fraction(u, phi[u]) for u, w in weights.items())
    assert all(sum(w / u for u, w in weights.items() if gcd(u, v) == v) == x[v] for v in x)
    assert sum(weights[u] * weights[v] / lcm(u, v) for u in x for v in x) == 1 / g
