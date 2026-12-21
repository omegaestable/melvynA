"""Host checks for the proposed short-relation preservation lemma."""

from collections import Counter
from itertools import combinations, product


def test_initial_laurent_obstruction():
    factor = {(1, 0): 1, (0, 1): 1, (0, 0): -1}
    quotient = {(2, 0): 1, (0, 2): 1, (0, 0): 1, (1, 1): -1, (1, 0): 1, (0, 1): 1}
    result = Counter()
    for (a, b), x in factor.items():
        for (c, d), y in quotient.items():
            result[a + c, b + d] += x * y
    assert result == Counter({(3, 0): 1, (0, 3): 1, (0, 0): -1, (1, 1): 3})
    assert sum(map(abs, quotient.values())) == 6


def trees(n):
    # Every connected component of interest has at most four trivalent vertices.
    for edges in combinations(combinations(range(n), 2), n - 1):
        adj = [set() for _ in range(n)]
        for u, v in edges:
            adj[u].add(v)
            adj[v].add(u)
        seen = {0}
        for _ in range(n):
            seen.update(set().union(*(adj[i] for i in seen)))
        if len(seen) == n:
            yield adj


def test_only_possible_new_component_is_three_tipped_star():
    found = 0
    for n in range(1, 5):
        for adj in trees(n):
            # None = old vertex, -1 = boundary tip, neighbor index = internal tip.
            choices = [
                [None, *neighbors, *([-1] if len(neighbors) < 3 else [])] for neighbors in adj
            ]
            for tips in product(*choices):
                if all(t is None for t in tips):
                    continue
                if any(t is not None and t >= 0 and tips[t] == i for i, t in enumerate(tips)):
                    continue
                # Each base height is forced by a leaf's boundary and edge matching.
                leaf = next(i for i in range(n) if len(adj[i]) < 2)
                heights = {leaf: 0}
                todo = [leaf]
                while todo:
                    i = todo.pop()
                    for j in adj[i]:
                        if j not in heights:
                            heights[j] = heights[i] + int(tips[i] == j) - int(tips[j] == i)
                            todo.append(j)
                boundary = [
                    heights[i] + int(tips[i] == -1 and k == 0)
                    for i in range(n)
                    for k in range(3 - len(adj[i]))
                ]
                if any(boundary):
                    continue
                found += 1
                assert n == 4 and sorted(map(len, adj)) == [1, 1, 1, 3]
                center = next(i for i in range(n) if len(adj[i]) == 3)
                assert tips[center] is None and heights[center] == 1
                assert all(tips[j] == center and heights[j] == 0 for j in adj[center])
    assert found == 4  # One possibility per choice of labelled center.
