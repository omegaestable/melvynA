"""Small actual-interval controls. No asymptotic inference or provider access."""

from decimal import Decimal, localcontext
from fractions import Fraction
from math import isqrt, prod


def grid_minimum(size, degree):
    """Exact minimum on 1,...,size with value one at zero. See grid-proof.md."""
    if not 0 <= degree < size:
        raise ValueError("Expected 0 <= degree < size")
    rho = prod(Fraction(size - r, size + r + 1) for r in range(degree + 1))
    return rho / (1 - rho)


def minimum(bins, degree):
    """Weighted least squares via exact normal equations for the nonconstant terms."""
    if degree < 0 or any(x < 0 for x in bins) or not bins:
        raise ValueError("Expected nonnegative bins and degree")
    if sum(b > 0 for b in bins[1:]) <= degree:
        return Fraction(bins[0])
    moment = [sum(b * j**r for j, b in enumerate(bins)) for r in range(2 * degree + 1)]
    # The positive support suffices for invertibility. The equations impose
    # orthogonality to every variation with zero constant coefficient.
    rows = [
        [Fraction(moment[r + s]) for s in range(1, degree + 1)] + [Fraction(-moment[r])]
        for r in range(1, degree + 1)
    ]
    for i, row in enumerate(rows):
        pivot = row[i]
        rows[i] = [v / pivot for v in row]
        for j, other in enumerate(rows):
            if i != j:
                rows[j] = [v - other[i] * u for u, v in zip(rows[i], other, strict=True)]
    # The residual is orthogonal to P-1, so its squared norm equals <P,1>.
    return Fraction(moment[0]) + sum(row[-1] * moment[i] for i, row in enumerate(rows, 1))


def screened(k):
    """Sieve every allowed start for the small fixed regression cases."""
    if not 2 <= k <= 5:
        raise ValueError("Finite control covers k = 2,...,5")
    with localcontext() as ctx:
        ctx.prec = 42
        height = int(Decimal(3 * k).exp())
    root = isqrt(height)
    hits = bytearray(height + 1)
    step = 1
    for p in range(2, root + 1):
        if hits[p]:
            continue
        if p <= k:
            step *= p
        if p**3 <= height:
            hits[p::p] = bytes([255]) * (height // p)
        else:
            for x in range(p, height + 1, p):
                if hits[x] != 255:
                    hits[x] += 1
    bins = [0] * (2 * k + 1)
    for n in range(root + 1, height - (k - 1) * step + 1):
        if hits[n] == 255:
            continue
        count = sum(hits[n : n + k * step : step])
        if count < 255:
            bins[count] += 1
    return bins


if __name__ == "__main__":
    for k in range(2, 6):
        b = screened(k)
        print(k, b, minimum(b, k // 2))
