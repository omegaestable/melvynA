"""Exhaustively scan fixed endpoints with B=1 and theta=3/4 for small k.

For M>=16, M**(3/4)<=M/2. If B=1 and H=(k-1)Q, then
M-floor(M**(3/4))-1<2H, hence M<4H+2. Smaller M are also below
the bound for k>=3. All roots and primality decisions are exact.
"""

import argparse
from math import isqrt

# Keep direct execution from a source checkout available without installation.
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from melvyna.arithmetic import difference_count, primality, primorial


def scan(k):
    q = primorial(k)
    height = (k - 1) * q
    limit = 4 * height + 4
    prime = primality(limit)
    endpoints = []
    survivors = []
    for endpoint in range(height + 1, limit + 1):
        if not prime[endpoint]:
            continue
        cutoff = isqrt(isqrt(endpoint**3))
        if difference_count(k, endpoint, cutoff, q) != 1:
            continue
        endpoints.append(endpoint)
        if all(prime[endpoint - j * q] for j in range(1, k)):
            survivors.append(endpoint)
    return len(endpoints), survivors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-k", type=int, default=16)
    args = parser.parse_args()
    if not 3 <= args.max_k <= 16:
        parser.error("--max-k must be between 3 and 16")
    for k in range(3, args.max_k + 1):
        count, survivors = scan(k)
        print(f"k={k} endpoints={count} survivors={survivors}")


if __name__ == "__main__":
    main()
