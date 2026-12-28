"""Independent finite controls for the polynomial test, with no provider calls."""

from fractions import Fraction
from math import isqrt

import pytest

from examples.erdos200.screened_starts import grid_minimum, minimum, screened


def test_grid_identity_and_weighted_bound():
    for size in range(1, 14):
        for d in range(size):
            value = grid_minimum(size, d)
            assert minimum([0] + [1] * size, d) == value
            bins = [4] + [(j * 7 + size) % 5 for j in range(1, size + 1)]
            assert 0 <= minimum(bins, d) - bins[0] <= max(bins[1:]) * value
    assert minimum([3, 0, 8, 0, 2], 2) == 3
    assert minimum([0, 5, 1], 1) == Fraction(5, 9)


@pytest.mark.parametrize("k,height,step", [(2, 403, 2), (3, 8103, 6)])
def test_actual_interval_by_trial_division(k, height, step):
    primes = [p for p in range(2, isqrt(height) + 1) if all(p % q for q in range(2, isqrt(p) + 1))]
    counts = [0] * (2 * k + 1)
    for n in range(isqrt(height) + 1, height - (k - 1) * step + 1):
        hits = {p for p in primes if any((n + j * step) % p == 0 for j in range(k))}
        if all(p**3 > height for p in hits):
            counts[len(hits)] += 1
    assert screened(k) == counts
