"""Independent finite check using the quotient addition table, without the cubic identity."""

from functools import reduce
from itertools import product


def check(p, group):
    """p is one of the small primes specified below. Use all ordered triples of classes."""
    if (
        1 not in group
        or 0 in group
        or any(a * b % p not in group for a, b in product(group, repeat=2))
    ):
        raise ValueError("Expected a multiplicative subgroup")

    def orbit(x):
        return frozenset(x * g % p for g in group)

    representatives = {orbit(x): x for x in range(p)}
    classes = list(representatives.values())
    table = {
        (x, y): {representatives[orbit(a + b)] for a in orbit(x) for b in orbit(y)}
        for x, y in product(classes, repeat=2)
    }

    def contains_zero(*args):
        def extend(values, y):
            return set().union(*(table[x, representatives[orbit(y)]] for x in values))

        return 0 in reduce(extend, args, {0})

    eligible = 0
    for x, y, z in product(classes, repeat=3):
        if not contains_zero(x, y, z):
            continue
        eligible += 1
        t = -x * y * z
        if not contains_zero(x**3, y**3, z**3, t, t, t):
            raise AssertionError((p, group, x, y, z))
    return len(classes) ** 3, eligible


def run():
    count = triples = eligible = 0
    for p in [2, 3, 5, 7, 11, 13]:
        # Remove coincident subgroups at the smallest primes.
        groups = {frozenset([1]), frozenset([1, p - 1]), frozenset(range(1, p))}
        for group in groups:
            total, passed = check(p, group)
            count += 1
            triples += total
            eligible += passed
    return {"quotients": count, "ordered_triples": triples, "zero_sum_triples": eligible}


if __name__ == "__main__":
    print(run())
