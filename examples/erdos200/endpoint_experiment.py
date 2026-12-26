"""Exact finite endpoint-sieve experiment. Standard library; deterministic.

Run: python examples/erdos200/endpoint_experiment.py
Counts use integers throughout; expected counts are displayed approximately.
"""

import json
import sys
from collections import Counter
from fractions import Fraction
from math import isqrt, prod

# Keep direct execution from a source checkout available without installation.
if not __package__:
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from melvyna.arithmetic import difference_count, primorial
from melvyna.arithmetic import primality as prime_table


def run(k, M, prime):
    if not 2 <= k < M < len(prime) or not prime[M]:
        raise ValueError("Expected a prime endpoint above k within the sieve")
    Q = primorial(k, prime)
    y = isqrt(M)
    H = difference_count(k, M, y, Q)
    ps = [p for p in range(k + 1, y + 1) if prime[p]]
    bad = [0] * (H + 1)
    hits = {}
    for p in ps:
        residues = {M * pow(j * Q, -1, p) % p for j in range(1, k)}
        assert len(residues) == k - 1 and 0 not in residues
        count = 0
        for r in residues:
            for m in range(r, H + 1, p):
                bad[m] += 1
                count += 1
        hits[p] = count
    assert bad[0] == 0
    # Independent direct divisibility check on a deterministic subrange.
    for m in range(1, min(H, 300) + 1):
        direct = sum(any((M - j * Q * m) % p == 0 for j in range(1, k)) for p in ps)
        assert bad[m] == direct
    # Independent primality-table check over the full actual interval.
    survivors = [m for m in range(1, H + 1) if bad[m] == 0]
    prime_progressions = [
        m for m in range(1, H + 1) if all(prime[M - j * Q * m] for j in range(1, k))
    ]
    assert survivors == prime_progressions
    hist = Counter(bad[1:])
    # Sum h_{p}(m)/(H*Delta) = ((k-1)H - p*hits)/(H*(p-k+1)).
    projection = {p: Fraction((k - 1) * H - p * hits[p], H * (p - k + 1)) for p in ps if H}
    neg = sorted(projection, key=projection.get)[:3]
    pos = sorted(projection, key=projection.get, reverse=True)[:3]
    density = prod((p - k + 1) / p for p in ps)
    return {
        "k": k,
        "M": M,
        "Q": Q,
        "y": y,
        "H": H,
        "prime_count": len(ps),
        "histogram": sorted(hist.items()),
        "survivor_count": len(survivors),
        "first_survivors": survivors[:10],
        "periodic_mean_prediction": round(H * density, 6),
        "negative": [(p, str(projection[p])) for p in neg if projection[p] < 0],
        "positive": [(p, str(projection[p])) for p in pos if projection[p] > 0],
    }


if __name__ == "__main__":
    print("Python", sys.version.split()[0])
    prime = prime_table(1_000_000)
    for k in range(4, 8):
        print(json.dumps(run(k, 999983, prime), sort_keys=True))
