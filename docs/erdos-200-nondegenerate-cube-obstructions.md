# Two tests for deleting diagonal cubes

**Status.** Elementary calculations by the analytic agent, 23 December
2026. They received one non-blind technical check; they have not been blind reviewed or formally verified. They
test specific proposed generalized-von-Neumann strategies; they do not
rule out other norms, prime-specific estimates, or a proof of Erdős 200.

Let `G=Z/NZ` with `N` prime, `k>=4`, `s=k-1`, and `N>2^s`. Such primes
exist with `N=exp(Ck+o(k))` for any fixed `C>log 2`, by Bertrand's
postulate. Every progression below with nonzero `d` has distinct terms.
Normalize a
nondegenerate progression average by

    T_k(f_0,...,f_(k-1))
      = E_{x in G, d in G\{0}} product_{j=0}^{k-1} f_j(x+jd).

The measure has `N(N-1)` equally weighted pairs `(x,d)`. A positive
integer count below one therefore requires a bound strictly below
`1/[N(N-1)]` after normalization.

## Fully injective cubes do not give a general von Neumann bound

Call a shift tuple `h=(h_1,...,h_s)` injective when its `2^s` subset
sums are all distinct in `G`. Such tuples exist: take
`h_i=2^(i-1)`. Form the usual Gowers cube product but average it only
over injective tuples. This is a natural way to remove every repeated
cube vertex; it is not generally a nonnegative statistic.

For `f=1_{0,...,k-1}`, each injective cube has `2^s>k` distinct
vertices, so its product is zero. Nevertheless the progressions
`(0,1,...,k-1)` and its reverse both lie in the support, giving

    T_k(f,...,f) >= 2/[N(N-1)].                            (1)

Thus no zero-error inequality bounding `T_k` by a quantity that
vanishes when this injective-cube statistic vanishes can hold. Even an
added error `o(N^(-2))` cannot repair such a bound, which matters at
the resolution required to exclude one progression.

The statistic can also be negative. Take `f=1_{0}-1/N` and write
`d=2^s`. For any fixed injective shifts, exactly `d` choices of `x`
place one cube vertex at zero; the other `N-d` choices place none
there. Since `d` is even, the average over `x` is exactly

    (N-d)/N * N^(-d)
      - d/N * (1-1/N) N^(-(d-1))
      = (1-d) N^(-d) < 0.                                  (2)

This value is independent of the chosen injective shifts. Thus the
raw deleted-cube average cannot be a real nonnegative Gowers norm.
Taking an absolute value creates a different statistic and does not
remove the counterexample in (1).

## A conditioned dual norm has a one-progression floor

For each slot `j`, define a direct nondegenerate AP dual seminorm by

    D_(k,j)(f) = sup_{|g_i|<=1, i!=j}
       |E_{x,d!=0} f(x+jd) product_{i!=j} g_i(x+id)|,
    D_k(f)=max_j D_(k,j)(f).

This is an actual pointwise control by definition, without asserting a
deleted-cube inequality. Let `P` be the ordinary prime indicator on
representatives `{0,...,N-1}`, let `delta=E P`, and put `f=P-delta`.
Choose a prime representative `p`, any `d_0!=0`, and
`x_0=p-(k-1)d_0`. In slot `k-1` take

    g_0=1_{x_0},  g_1=1_{x_0+d_0},  g_i=1 for i>=2.

The first two tests force the unique pair `(x,d)=(x_0,d_0)`, so

    D_k(f) >= (1-delta)/[N(N-1)].                           (3)

The standard telescoping expansion has no hidden `2^k` factor:

    |T_k(P,...,P)-delta^k|
       <= sum_{j=0}^{k-1} delta^j D_(k,j)(f)
       <= D_k(f)/(1-delta).                                 (4)

Thus the upper bound supplied by (4) is at least the one-progression
threshold, by (3), even before adding the nonnegative main term. In
the scale `log N=Theta(k)`, PNT gives `delta~1/log N` and hence
`delta^k=o(N^(-2))`; the generic triangle inequality still cannot
prove the absolute exclusion. The singleton tests are allowed by the
unrestricted supremum. A norm restricted to special prime-derived
tests, or an argument exploiting cancellation between terms of the
telescoping expansion, could behave differently; neither is analyzed
or ruled out here.

The same floor applies directly to integer progressions without wrap.
Let `H` be the number of pairs `(x,d)` with `x,d>=1` and
`x+(k-1)d<=N`, and average over those pairs instead. Choose a prime
`p in [N/2,N]`, guaranteed by Bertrand, and set `d_0=1`,
`x_0=p-(k-1)>=1`. In the exponential-`N` regime all terms of this
test progression also exceed `sqrt(N)` for large `k`. The same
singleton tests isolate one admissible
pair, so the analogous interval dual norm is at least `(1-delta)/H`.
The one-progression threshold is `1/H`; the telescoping triangle bound
therefore cannot be strictly below it. Since `H<=N^2`, the main term
`delta^k=o(1/H)` in the exponential-`N` regime as well.

## Partial deletion

Deleting only shifts `h_i=0` also fails to remove all concentrated
cubes. For `f=1_{0,...,k-1}` and `s=k-1`, the tuple
`h_1=...=h_s=1` and `x=0` contributes a positive cube even though
all shifts are nonzero. Its contribution to the normalized cube
average is at least `1/[N(N-1)^s]`, whose `1/2^s` power tends to one
when `log N=O(k)`. This is a lower bound on the deleted cube average
for this nonnegative indicator, not a claim that such an average is a
norm for arbitrary functions.


## Finite check

Using exact rational arithmetic for N=17, k=4 and shifts (1,2,4),
the cube vertices are the eight distinct residues 0,...,7. The centered
singleton has x-averaged cube product -7/6975757441, in agreement with
(2); the support {0,1,2,3} contains a nondegenerate four-term
progression while every injective cube product on that support vanishes.
This finite check does not establish the general assertions.
