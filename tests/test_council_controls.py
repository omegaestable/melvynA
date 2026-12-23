"""Post-run mathematical checks. Never included in solver packets."""

from collections import deque
from itertools import permutations, product


def test_fixed_leaves_do_not_have_exponential_multiplicity():
    # Join two complete binary trees at their roots. Count shortest paths for
    # one fixed pair of leaves, not possible endpoint pairs.
    for depth in range(1, 7):
        edges = {0: {1}, 1: {0}}
        leaves = [0, 1]
        for _ in range(depth):
            next_leaves = []
            for parent in leaves:
                for _ in range(2):
                    child = len(edges)
                    edges[child] = {parent}
                    edges[parent].add(child)
                    next_leaves.append(child)
            leaves = next_leaves
        x, y = leaves[0], leaves[-1]
        dist = {x: 0}
        ways = {x: 1}
        todo = deque([x])
        while todo:
            v = todo.popleft()
            for w in edges[v]:
                if w not in dist:
                    dist[w] = dist[v] + 1
                    ways[w] = 0
                    todo.append(w)
                if dist[w] == dist[v] + 1:
                    ways[w] += ways[v]
        assert dist[y] == 2 * depth + 1 and ways[y] == 1


def test_sign_and_krasner_zero_cases():
    for elements in ({-1, 0, 1}, {0, 1}):
        sign = len(elements) == 3

        def add(a, b, sign=sign, elements=elements):
            if not a or not b:
                return {a or b}
            if not sign or a != b:
                return elements
            return {a}

        def zero(*terms):
            acc = {0}
            for term in terms:
                acc = {z for v in acc for z in add(v, term)}
            return 0 in acc

        assert zero(0, 0, 0)
        if sign:
            # One opposite pair can supply the sole witness for zero.
            assert zero(1, 1, -1) and not zero(1)
        matches = 0
        for x, y, z in product(elements, repeat=3):
            if zero(x, y, z):
                matches += 1
                t = (-1 if sign else 1) * x * y * z
                assert zero(x**3, y**3, z**3, t, t, t)
        assert matches == (13 if sign else 5)


def test_six_relation_fusion_never_permits_the_last_deletion():
    # Vertices are the six scalar multipliers of the original zero triple.
    # Each mixed monomial occurs in two rows with opposite signs.
    multipliers = ("xx", "yy", "zz", "xy", "yz", "xz")
    edges = []
    for positive in multipliers[:3]:
        for negative in multipliers[3:]:
            common = {"".join(sorted(positive + x)) for x in "xyz"} & {
                "".join(sorted(negative + x)) for x in "xyz"
            }
            if common:
                assert len(common) == 1
                edges.append((positive, negative))
    assert len(edges) == 6
    for order in permutations(edges):
        component = {v: {v} for v in multipliers}
        for i, (u, v) in enumerate(order):
            # The two-premise fusion rule requires two separate relations.
            assert (component[u] == component[v]) == (i == 5)
            merged = component[u] | component[v]
            for vertex in merged:
                component[vertex] = merged
