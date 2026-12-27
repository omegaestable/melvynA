"""Offline audit of the two proposed endpoint estimates. No model text is executed."""

import argparse
import json
import math
from contextlib import closing
from itertools import pairwise

from melvyna.arithmetic import primality, primorial
from melvyna.campaign_index import rebuild
from melvyna.context import request_bytes
from melvyna.council import ERDOS_200
from melvyna.credentials import ProblemError
from melvyna.frontier import packet, reconstruct
from melvyna.storage import Journal, digest, save, write

LEMMAS = {
    "A": {
        "§2 prime number theorem and dyadic consequences": "cited theorem",
        "§3 positive multiplier parametrization and hit budget (1)–(2)": "proved in packet",
        "§4.1 local Fourier coefficients and diagonal mean (4)": "proved in packet",
        "§4.2 exact support and rank-vector mass (5)–(6)": "proved in packet",
        "§4.3 translated interval kernel and terminal denominator separation": "proved in packet",
        "§4.4 fixed-parameter optimization of (3)": "proved in packet",
        "§5 summed endpoints (7), B=1 (8), slab (9) for the matching unit": "proved in packet",
        "§5 separate reciprocal-set estimate, outside this review": "open",
        "Pointwise exclusion of the exceptional classes": "open",
    },
    "B": {
        "sharp15, first-hit maximizer and intermediate survivor sets": "computation",
        "PNT with error, Vaughan exponential sum estimate, Dirichlet approximation": "cited theorem",
        "Explicit formula, zero counts, Landau–Page, Montgomery density, Burgess, Siegel": "cited theorem",
        "early, normalized local transforms and large exact rational denominators": "proved in packet",
        "early, separated offsets, two projections and contraction": "proved in packet",
        "early, small denominators and truncation of character coefficients": "proved in packet",
        "early, uniform exceptional term and Bonferroni tails": "proved in packet",
        "early, logarithmic density on the stated V range": "proved in packet",
        "filter, Chebyshev approximation used for the restricted sum": "proved in packet",
        "filter, separate all-B deletion and lower conductor cutoff, outside this audit": "open",
        "packets, normalized smooth sum, low conductors and grouped obstruction": "proved in packet",
        "Eventual signed S_hi bound in the restricted interval": "open",
        "Uniform signed exclusion over all positive multipliers": "open",
    },
}


def constants():
    log = math.log
    # One admissible fixed choice, before the k limit.
    m, beta, u, eta = 100, 0.00494, 1.007, 0.001
    assert (m + 1) * beta < 0.5 and 1 + eta < u and u**m > 2 + eta
    contraction = 0.34 * log(0.8) + 0.03 * log(3)
    sinc = math.sin(3 * math.pi / 8) / (3 * math.pi / 8)
    assert contraction < -0.04 and sinc < 0.8
    signed = 0.08
    assert 0.05 < signed < log(3) - 1 - 1 / 80
    powers = [0.4, 0.43, 0.45, 0.55]
    assert all(a < b for a, b in pairwise(powers))
    assert log(3) - 1.25 < signed
    return {
        "interval_supremum": 1 / (8 * log(2)),
        "fixed_parameters": [m, beta, u, eta],
        "fixed_coefficient": beta / (4 * log(u)),
        "terminal_saving": beta * (u**m - 2 - eta) / (u - 1),
        "offset_exponent": contraction,
        "sinc": sinc,
        "Burgess_power": -0.2 + 3 / 16 + 0.005,
        "density_exponents": {str(a): a * log(a) - (a - 1) * log(a - 1) for a in (2.001, 2.02)},
        "survivor_exponent": log(3) - 1,
        "margin": log(3) - 1 - 0.08,
        "edge_200_over_k_margin": log(3) - 1 - 1 / 80 - 0.08,
        "edge_2_over_k_upper_exponent": log(3) - 1.25,
    }


def first_hit():
    """Sieve by inverse residues, then independently factor the extremal witness."""
    k = 15
    q = primorial(k)
    x = (k - 1) * q
    lo, hi = 5 * x // 4 + 1, (3 * x - 1) // 2
    prime = primality(hi)
    survivors = [n for n in range(lo, hi + 1) if math.gcd(n, q) == 1]
    sets = {}
    for p in range(k + 1, 80):
        if prime[p]:
            inverse = pow(q, -1, p)
            survivors = [n for n in survivors if n * inverse % p >= k]
            if p in (43, 73, 79):
                sets[p] = survivors
    assert 554609 == 11 * 50419 and q % 11 == 0
    assert sets[43] == [554201, 566407, 579157, 591193, 596437, 609187, 613633, 621223, 621869]
    assert sets[73] == [613633] and not sets[79]
    witness = sets[73][0]
    assert prime[witness] and witness - 4 * q == 79 * 6247
    assert all((witness - j * q) % p for j in range(k) for p in range(2, 79) if prime[p])
    return {
        "k": k,
        "Q": q,
        "X": x,
        "inclusive_range": [lo, hi],
        "survivors": sets,
        "correction": "Nine survivors through 43. The extra entry 554609 equals 11 times 50419.",
        "maximum_least_hit": 79,
        "index": 4,
        "cofactor": 6247,
    }


def exact_slice():
    """Exhaust k=17, theta=3/4, B=1 by two tests on the exact prime interval."""
    k = 17
    q = primorial(k)
    x = (k - 1) * q

    def boundary(b):
        # M - floor(M^(3/4)) > bX iff M-bX > 0 and (M-bX)^4 > M^3.
        # M-M^(3/4) increases on [1,infinity).
        low, high = b * x, 2 * b * x
        assert (high - b * x) ** 4 > high**3
        while high - low > 1:
            mid = (low + high) // 2
            if (mid - b * x) ** 4 > mid**3:
                high = mid
            else:
                low = mid
        return high

    lo, hi = boundary(1), boundary(2) - 1
    prime = primality(hi)
    tests = [(p, pow(q, -1, p)) for p in range(k + 1, math.isqrt(hi - q) + 1) if prime[p]]
    assert tests[-1][0] <= 4007 and lo - x > 4007
    counts = {}
    survivors = []
    maximum = 0
    witness = None
    for m in range(lo, hi + 1):
        if not prime[m]:
            continue
        least = next((p for p, inv in tests if 0 < m * inv % p < k), None)
        if all(prime[m - j * q] for j in range(1, k)) != (least is None):
            raise ArithmeticError("Primality and modular tests disagree")
        if least is None:
            survivors.append(m)
        else:
            counts[least] = counts.get(least, 0) + 1
            if least > maximum:
                maximum = least
                witness = m
    assert not survivors and maximum == 311 and witness == 12136651
    assert witness - 9 * q == 311 * 24251
    return {
        "k": k,
        "Q": q,
        "X": x,
        "inclusive_range": [lo, hi],
        "theta": "3/4",
        "B": 1,
        "prime_endpoints": sum(counts.values()) + len(survivors),
        "first_hit_counts": counts,
        "maximum_least_hit": maximum,
        "witness": witness,
        "index": 9,
        "cofactor": 24251,
        "largest_test_prime": tests[-1][0],
        "survivors": survivors,
    }


def freeze(cid):
    path = rebuild(cid).parent
    index = json.loads((path / "index.json").read_bytes())
    result = {"constants": constants(), "finite": first_hit(), "exact_slice": exact_slice()}
    for letter, role in (("A", "opening"), ("B", "professor")):
        run, call = next(
            (run, c)
            for run in reversed(index["runs"])
            for c in reversed(run["calls"])
            if c["role"] == role and c["status"] == "ok"
        )
        with closing(Journal(run["run"], readonly=True)) as log:
            receipt = log.get(call["receipt"])
            if (
                receipt["actual"] != call["model"]
                or log.manifest["jobs"][0]["problem"] != ERDOS_200
            ):
                raise ProblemError("Unexpected source or statement")
            source = receipt["text"]
        data = json.loads(source)
        if letter == "A":
            argument, sep, tail = data["manuscript"].partition("## 6. ")
            if not sep or not all("### 4." + str(i) + "." in argument for i in (2, 3, 4)):
                raise ProblemError("Missing multiscale section")
            omitted = {
                "§§6 onward": digest(sep + tail),
                **{k: digest(v) for k, v in data.items() if k != "manuscript"},
            }
            gap = "Exclude even one exceptional progression. A small fraction does not suffice."
            test = "Reconstruct the rank-vector sum after translating the interval kernel."
        else:
            feedback = data["feedback"]
            argument = "\n\n".join(
                feedback[k] for k in ("retained", "failed_steps", "obstruction", "next_moves")
            )
            if "S_hi" not in argument or "LEMMA early" not in argument:
                raise ProblemError("Missing endpoint argument")
            omitted = {k: digest(v) for k, v in data.items() if k != "feedback"}
            gap = "Bound S_hi by exp(0.08k) eventually on the specified restricted slice."
            test = "Check the common exceptional coefficient before summing over J and test the smoothing edges."
        note = ERDOS_200 + "\n\n" + argument
        file = path / (letter + ".md")
        if file.exists() and file.read_bytes() != note.encode():
            raise ProblemError("Frozen audit packet changed. Keep its reviews separate.")
        if not file.exists():
            write(file, note)
        objections = (
            ["In the slab argument require r congruent to M modulo Q."]
            if letter == "A"
            else [
                result["finite"]["correction"],
                "For an edge counterexample require all k terms rough, unbounded k and sufficient weight.",
            ]
        )
        frozen = packet(
            ERDOS_200,
            argument,
            gap,
            test,
            source=digest(source),
            omitted=omitted,
            objections=objections,
        )
        assert reconstruct(frozen, argument, {})
        if request_bytes(frozen) > 48000:
            raise ProblemError("Audit argument exceeds 48000 bytes. Decompose explicitly.")
        save(path / (letter + "-packet.json"), frozen)
        reviews = {}
        for report in sorted(path.glob(letter + "-review-*.md")):
            if digest(note) not in report.read_text("utf8"):
                raise ProblemError("Review names a different artifact")
            reviews[report.name] = digest(report.read_bytes())
        result[letter] = {
            "run": run["run"],
            "slot": call["slot"],
            "receipt": call["receipt"],
            "source": digest(source),
            "reviewed_bytes": digest(note),
            "reports": reviews,
            "packet_bytes": request_bytes(frozen),
            "omitted": omitted,
            "lemmas": LEMMAS[letter],
        }
    save(path / "math-index.json", result)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign")
    print(freeze(parser.parse_args().campaign))
