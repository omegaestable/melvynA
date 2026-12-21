"""Enumerate labelled commutative hyperfields of order at most eight."""

from itertools import combinations_with_replacement, product

# Integers 0,...,n-1 label the multiplicative group. 0 labels its unit.
ZERO = -1


def check_group(n, klein=False):
    def mul(a, b):
        if ZERO in (a, b):
            return ZERO
        return a ^ b if klein else (a + b) % n

    group = range(n)
    elements = range(-1, n)
    triples = list(combinations_with_replacement(group, 3))

    # Encode 0 in a+b+c by a bit for the orbit under scaling and permutations.
    def orbit(t):
        return min(tuple(sorted(mul(a, u) for a in t)) for u in group)

    bits = {key: 1 << i for i, key in enumerate(sorted(set(map(orbit, triples))))}
    test = {(a, b, c): bits[orbit((a, b, c))] for a, b, c in product(group, repeat=3)}
    tables = eligible = residual = 0
    for sign in group:
        if mul(sign, sign) != 0:
            continue
        neg = {a: mul(sign, a) for a in elements}
        for mask in range(1 << len(bits)):
            add = {
                (a, b): {c for c in group if mask & test[a, b, neg[c]]}
                | ({ZERO} if a == neg[b] else set())
                for a, b in product(group, repeat=2)
            }
            if not all(add.values()):
                continue
            for a in elements:
                add[a, ZERO] = add[ZERO, a] = {a}

            def plus(values, b, add=add):
                return set().union(*(add[a, b] for a in values))

            if any(
                plus(add[a, b], c) != plus(add[b, c], a) for a, b, c in product(group, repeat=3)
            ):
                continue
            tables += 1
            for x, y, z in combinations_with_replacement(elements, 3):
                if neg[z] not in add[x, y]:
                    continue
                eligible += 1
                if (
                    all(len(add[a, b]) > 1 for a, b in ((x, y), (y, z), (z, x)))
                    and not x == y == z == neg[x]
                ):
                    residual += 1
                t = neg[mul(mul(x, y), z)]
                acc = {ZERO}
                for term in [mul(mul(a, a), a) for a in (x, y, z)] + [t] * 3:
                    acc = plus(acc, term)
                if ZERO not in acc:
                    raise AssertionError((n, klein, sign, mask, x, y, z))
    return tables, eligible, residual


if __name__ == "__main__":
    for order in range(1, 8):
        print(f"C{order}", check_group(order))
    print("V4", check_group(4, True))
