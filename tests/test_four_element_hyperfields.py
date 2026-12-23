"""Independent check of panel 05's two-cell parameterization. No solver inputs."""

from itertools import product


def test_four_element_hyperfields():
    # Encode 1, g, g^2 by 1, 2, 3. Since -1 has order dividing 2, negation is identity.
    h = range(4)
    triples = list(product(h, repeat=3))

    def mul(a, b):
        return 1 + (a + b - 2) % 3 if a and b else 0

    def scale(a, values):
        return {mul(a, b) for b in values}

    sets = [{i + 1 for i in range(3) if mask & (1 << i)} for mask in range(8)]
    valid = []
    eligible = 0
    for a, b in product(sets, sets[1:]):
        # Distributivity and commutativity force every nonzero pair from these cells.
        table = {(0, i): {i} for i in h}
        for x in (1, 2, 3):
            table[x, 0] = {x}
            table[x, x] = scale(x, {0} | a)
            y = mul(x, 2)
            table[x, y] = table[y, x] = scale(x, b)

        def add(*terms, table=table):
            acc = {0}
            for t in terms:
                acc = {v for u in acc for v in table[u, t]}
            return acc

        if any((z in table[x, y]) != (y in table[x, z]) for x, y, z in triples):
            continue
        if any(add(x, y, z) != add(z, y, x) for x, y, z in triples):
            continue
        valid.append((a, b))
        for x, y, z in triples:
            assert scale(x, table[y, z]) == table[mul(x, y), mul(x, z)]
            if 0 in add(x, y, z):
                eligible += 1
                p = mul(mul(x, y), z)
                assert 0 in add(int(bool(x)), int(bool(y)), int(bool(z)), p, p, p)

    assert ({1, 3}, {2, 3}) in valid
    assert (len(valid), eligible) == (9, 252)
