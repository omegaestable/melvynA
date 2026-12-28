"""Exact finite checks of the identities behind docs/erdos-200-sparse-hits.md."""

from fractions import Fraction
from itertools import combinations
from math import comb, factorial, isqrt, prod

import pytest


def prime(n):
    return n >= 2 and all(n % p for p in range(2, isqrt(n) + 1))


@pytest.mark.parametrize("height,k,step", [(169, 3, 6), (169, 3, 30), (289, 4, 12)])
def test_crt_moments_and_signed_sieve(height, k, step):
    z = isqrt(height)
    primes = [p for p in range(2, z + 1) if prime(p)]
    v = {p: Fraction(1 if step % p == 0 else k, p) for p in primes}
    delta = prod(1 - x for x in v.values())
    starts = range(z + 1, height - (k - 1) * step + 1)
    hits = []
    survivors = 0
    for n in starts:
        terms = [n + j * step for j in range(k)]
        hit = {p for p in primes if any(x % p == 0 for x in terms)}
        assert prod(hit) <= prod(terms) <= height**k
        assert (not hit) == all(map(prime, terms))
        survivors += not hit
        hits.append(hit)
    # Exact floor(log H / log Y), including Y^m = H. Check both inequalities in (3).
    for y in range(2, z + 1):
        m = 0
        while y ** (m + 1) <= height:
            m += 1
        small = {p for p in primes if p <= y}
        mu = sum(v[p] for p in small)
        for subset in combinations(small, m):
            count = sum(set(subset) <= hit for hit in hits)
            assert count <= 2 * height * prod(v[p] for p in subset)
        for threshold in range(m, len(small) + 1):
            count = sum(len(hit & small) >= threshold for hit in hits)
            first = 2 * mu**m / (factorial(m) * comb(threshold, m))
            assert Fraction(count, height) <= first <= 2 * (mu / (threshold - m + 1)) ** m

    # Artificial cutoffs exercise the union, its complement and normalization.
    # Finite tests cannot establish the asymptotic estimate (1).
    low = high = absolute = Fraction()
    allowed = [hit for hit in hits if all(2 * v[p] <= 1 for p in hit)]
    witness = max(allowed, key=len)
    twisted = Fraction()
    for size in range(len(primes) + 1):
        for support in combinations(primes, size):
            normalized = delta * sum(
                prod((v[p] - int(p in hit)) / (1 - v[p]) for p in support) for hit in hits
            )
            twisted += (-1) ** len(witness.intersection(support)) * normalized
            if prod(support) <= 50 or size <= 2:
                low += normalized
                absolute += abs(normalized)
            else:
                high += normalized
    assert low + high == survivors
    assert abs(survivors - high) <= absolute
    assert twisted >= 2 ** len(witness) * prod(1 - v[p] for p in witness)
