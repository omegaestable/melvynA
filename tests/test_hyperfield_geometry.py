"""Finite checks of the seed in docs/hyperfield-counterexample.md."""

from itertools import permutations


def test_difference_seed():
    def diff(x, y):
        return tuple(a - b for a, b in zip(x, y, strict=True))

    origin, a, b, t = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
    p, q, w = (3, 0, 0), (0, 3, 0), (1, 1, 0)
    seed = {origin, a, b} | {diff(v, t) for v in (p, q, w)}
    differences = {diff(x, y): (x, y) for x, y in permutations(seed, 2)}
    assert len(differences) == 30
    assert diff(origin, t) not in seed

    # Recover the unique translate from the ordered difference alone.
    def line_shift(x, y):
        d, e = differences[diff(x, y)]
        assert diff(x, d) == diff(y, e)
        return diff(x, d)

    assert line_shift(a, b) == origin
    assert line_shift(p, q) == line_shift(q, w) == line_shift(w, p) == t
    assert diff(origin, line_shift(p, q)) not in seed
