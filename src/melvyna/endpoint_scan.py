"""Bounded, exact Erdős 200 controls. Never execute model-supplied code locally."""

import json
import math
import uuid
from functools import lru_cache

from .storage import HOME, digest, save

QUESTION = (
    "For each integer k from 7 through 14 inclusive let Q be the product of primes <=k "
    "and X=(k-1)Q. Enumerate prime M in (5X/4,7X/4]. For j=1,...,k-1 test M-jQ. "
    "Return integer rows [k, number of M, number with no term divisible by a prime "
    "k<p<=2k, number with none for k<p<=k^2, number with all terms prime]. "
    "Count divisibility even when the term equals p. Use exact integer comparisons."
)
PROBE = {
    "task": QUESTION,
    "instructions": (
        "Numerics only. Use one local Python standard-library computation on the project CPU, "
        "one core, under 30 seconds and 128 MiB. No network, environment inspection, files, "
        "installation, subprocesses or delegation. Return only the JSON array of rows. "
        "If computation is unavailable return null."
    ),
}


@lru_cache(maxsize=1)
def rows():
    # Largest endpoint is floor(7 * 13 * 30030 / 4).
    limit = 7 * 13 * 30030 // 4
    prime = bytearray(b"\x01") * (limit + 1)
    prime[:2] = b"\x00\x00"
    for p in range(2, math.isqrt(limit) + 1):
        if prime[p]:
            prime[p * p :: p] = bytes((limit - p * p) // p + 1)
    result = []
    for k in range(7, 15):
        q = math.prod(p for p in range(2, k + 1) if prime[p])
        x = (k - 1) * q
        # M/Q modulo p lies in [1,k-1] exactly when there is a hit.
        tests = [(p, pow(q, -1, p)) for p in range(k + 1, k * k + 1) if prime[p]]
        total = short = square = actual = 0
        for m in range(5 * x // 4 + 1, 7 * x // 4 + 1):
            if not prime[m]:
                continue
            total += 1
            hit = next((p for p, inv in tests if 0 < m * inv % p < k), None)
            short += hit is None or hit > 2 * k
            square += hit is None
            actual += all(prime[m - j * q] for j in range(1, k))
        result.append([k, total, short, square, actual])
    return result


def evidence():
    return {
        "question": QUESTION,
        "rows": rows(),
        "source": "melvyna.endpoint_scan.rows",
        "scope": "Exact finite control only. No asymptotic inference.",
        "sha256": digest(rows()),
    }


@lru_cache(maxsize=88)
def slab(k, i):
    """One exhaustive bin. A prime divisor must give a *proper* factor."""
    if k not in range(7, 15) or i not in range(11):
        raise ValueError("Outside the bounded slab experiment")
    q = math.prod(n for n in range(2, k + 1) if all(n % d for d in range(2, n)))
    x = (k - 1) * q
    lo, hi = ((3 + 2 * i) * x + 19) // 20, (19 + 2 * i) * x // 20
    # Mark all composites and those with a prime factor at most k^2.
    composite = bytearray(hi + 1)
    small = bytearray(hi + 1)
    for p in range(2, math.isqrt(hi) + 1):
        if not composite[p]:
            composite[p * p :: p] = b"\x01" * ((hi - p * p) // p + 1)
            if p <= k * k:
                small[p * p :: p] = b"\x01" * ((hi - p * p) // p + 1)
    units = [r for r in range(1, q) if math.gcd(r, q) == 1]
    counts, examples = {}, {}
    for label, mask in (("k^2", small), ("k^8", composite)):
        missing = [r for r in units if not any(mask[lo + (r - lo) % q : hi + 1 : q])]
        counts[label], examples[label] = len(missing), missing[:3]
    return {
        "k": k,
        "i": i,
        "Q": q,
        "integer_interval": [lo, hi],
        "units": len(units),
        "uncovered": counts,
        "first_uncovered": examples,
        "definition": "Count units r mod Q with no uw in this closed interval congruent to r, "
        "2<=u<=cutoff, w>=2. Here sqrt(hi)<k^8 so this latter test detects any composite. "
        "Finite arithmetic only. A missing unit need not lift to an admissible endpoint.",
        "source": "melvyna.endpoint_scan.slab",
    }


def controls(index):
    """Start at the k=13 countertest, then rotate through all 88 bins."""
    k, i = 7 + (index + 6) % 8, index // 8 % 11
    return [slab(k, i), slab(k, (i + 1) % 11)]


def compare(row):
    try:
        answer = json.loads(row.get("answer") or "null")
        same = digest(answer) == digest(rows())
    except (ValueError, RecursionError):
        same = False
    calls = {
        r.get("call_id")
        for r in row["records"]
        if r["kind"] == "tool_call"
        and r.get("name") in ("python", "python_exec", "exec_command", "shell")
    }
    tool = any(
        r["kind"] == "tool_result"
        and r.get("call_id") in calls
        and r.get("call_id")
        and not r.get("error_code")
        for r in row["records"]
    )
    return {
        "status": row["status"],
        "execution_tool_observed": tool,
        "exact_match": row["status"] == "coordinator_answer" and same,
    }


async def probe():
    from .native import wave

    trial = uuid.uuid4()
    path = HOME / "native" / trial.hex[:16]
    await wave([PROBE], trial=trial, seconds=180, effort="high", numerical=True)
    result = compare(json.loads((path / "0.json").read_bytes()))
    save(path / "comparison.json", result)
    return result
