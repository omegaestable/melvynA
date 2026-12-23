"""Exhaustively scan fixed endpoints with B=1 and theta=3/4 for small k.

For M>=16, M**(3/4)<=M/2. If B=1 and H=(k-1)Q, then
M-floor(M**(3/4))-1<2H, hence M<4H+2. Smaller M are also below
the bound for k>=3. All roots and primality decisions are exact.
"""

import argparse
from math import isqrt

from examples.erdos200.primitive_rough import primality


def scan(k):
    small = primality(k)
    primorial = 1
    for p in range(2, k + 1):
        if small[p]:
            primorial *= p
    height = (k - 1) * primorial
    limit = 4 * height + 4
    prime = primality(limit)
    endpoints = []
    survivors = []
    for endpoint in range(height + 1, limit + 1):
        if not prime[endpoint]:
            continue
        cutoff = isqrt(isqrt(endpoint**3))
        if (endpoint - cutoff - 1) // height != 1:
            continue
        endpoints.append(endpoint)
        if all(prime[endpoint - j * primorial] for j in range(1, k)):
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
