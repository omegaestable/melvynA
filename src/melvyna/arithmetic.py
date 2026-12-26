"""Exact finite arithmetic shared by the endpoint controls and example sweeps."""

from math import isqrt, prod


def primality(limit):
    if limit < 0:
        raise ValueError("Negative sieve bound")
    prime = bytearray(b"\x01") * (limit + 1)
    prime[:2] = bytes(min(limit + 1, 2))
    for p in range(2, isqrt(limit) + 1):
        if prime[p]:
            prime[p * p :: p] = b"\x00" * ((limit - p * p) // p + 1)
    return prime


def primorial(k, prime=None):
    """Product of primes through k, inclusive."""
    if prime is None:
        prime = primality(k)
    if not 0 <= k < len(prime):
        raise ValueError("Primorial outside sieve")
    return prod(p for p in range(2, k + 1) if prime[p])


def difference_count(k, endpoint, cutoff, q):
    """Count positive m with endpoint - (k-1)qm strictly above cutoff."""
    if k < 2 or q < 1:
        raise ValueError("Expected length >= 2 and positive step unit")
    return max(0, (endpoint - cutoff - 1) // ((k - 1) * q))
