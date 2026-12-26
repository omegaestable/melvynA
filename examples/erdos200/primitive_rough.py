"""Exhaustively search bounded primitive rough composite progressions.

For each k, all prime factors of every term must exceed k and every term
must be composite. A k-term k-rough progression has difference divisible
by P_k: otherwise its k indices hit zero modulo some p <= k. The search
uses exactly this necessary condition, then checks gcd(first,difference).
Results are finite statements only, not evidence of an asymptotic bound.
"""

import argparse
import json
from math import gcd

# Keep direct execution from a source checkout available without installation.
if not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from melvyna.arithmetic import primality
from melvyna.arithmetic import primorial as prime_product


def solve(k, limit, prime):
    if not 2 <= k <= limit < len(prime):
        raise ValueError("Expected 2 <= k <= limit within sieve")
    primes = [p for p in range(2, k + 1) if prime[p]]
    primorial = prime_product(k, prime)
    rough = bytearray(b"\x01") * (limit + 1)
    for p in primes:
        rough[p::p] = b"\x00" * (limit // p)
    packed = bytearray((limit + 8) // 8)
    for n in range(2, limit + 1):
        if rough[n] and not prime[n]:
            packed[n // 8] |= 1 << (n % 8)
    allowed = int.from_bytes(packed, "little")

    best = limit + 1
    witness = None
    d = primorial
    while 2 + (k - 1) * d < best:
        candidates = allowed
        for i in range(1, k):
            candidates &= allowed >> (i * d)
            if not candidates:
                break
        while candidates:
            bit = candidates & -candidates
            a = bit.bit_length() - 1
            endpoint = a + (k - 1) * d
            if endpoint >= best:
                break
            if gcd(a, d) == 1:
                best = endpoint
                witness = {"a": a, "d": d, "endpoint": endpoint}
                break
            candidates ^= bit
        d += primorial
    return {"k": k, "limit": limit, "primorial": primorial, "witness": witness}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=200_000)
    parser.add_argument("--max-k", type=int, default=10)
    args = parser.parse_args()
    if args.max_k < 2 or args.limit < args.max_k:
        parser.error("require limit >= max-k >= 2")
    prime = primality(args.limit)
    print(json.dumps([solve(k, args.limit, prime) for k in range(2, args.max_k + 1)], indent=2))


if __name__ == "__main__":
    main()
