# An endpoint-uniform relative survivor bound

**Status.** New elementary candidate by the analytic agent, 23 December
2026. Frozen audit `65651f6fccfe4f12` returned one pass and one uncertain
verdict, so the audit is disputed. Both reports reconstructed the bound.
The uncertain report incorrectly said primality of `M` was irrelevant to
the distinctness of the bad residues: if `p|M`, those residues all collapse
to zero. The proof below correctly uses prime `M>p`, so this does not
invalidate that argument. The same report's numerical example chooses
`M>2B(k-1)Q` while treating `B=k^40` as the defined endpoint interval
length; for fixed `theta<1` and large `k` those conditions are inconsistent.
These mistakes are in the report, not the proof text. The candidate has
no formal verification or
novelty assessment. It is an upper bound for the proportion of
surviving positive differences, not an exclusion of a single survivor.
The exact Erdős 200 target and prior results are recorded in
`docs/erdos-200-session-2026-12-23.md`.

Fix `C>0` and `1/2<theta<1`. Let `k` tend to infinity, let `M` be prime,
let `Q=product_{p<=k}p`, let `y=M^theta`, and let

    B=floor((M-floor(y)-1)/((k-1)Q)).

Suppose `1<=B<=exp(Ck)`. Let `T` be the number of integers
`1<=m<=B` for which every term `M-jQm`, `0<=j<k`, has no prime
divisor at most `y`. Then uniformly in these parameters, for all
sufficiently large `k`,

    T <= 3 B^(1-1/(40 log k)).                              (1)

In particular, the bound applies to prime progressions because all
terms lie above the cutoff. For any fixed `eta>0`, the subrange
`B>=exp(eta k)` gives

    T <= 3 B exp(-eta k/(40 log k)).                        (1a)

The host proposed the stronger `B`-dependent quantifier in (1), and
the structural agent observed that the factor 3 covers small `B`.
The two reviewers saw identical attribution-free mathematical text,
SHA-256 `9cbf87ca985eedea95c78de722cf3e4e4a12f241510e0ceeec7f30a6c8fb2880`.

## Proof by a growing fixed set of positions

Put

    x=log B/(20 log k),
    t=floor(x),
    r=4t,
    P={p prime: k<p<=k^2}.

If `x<2`, (1) follows from `T<=B` because `3 exp(-x/2)>3/e>1`.
For the remainder assume `x>=2`. Then `t>=2` and `B>=k^40`. For
sufficiently large `k`, `t<k`, since the upper bound on `B` makes
`t=O_C(k/log k)`. Also `B<=M`, so `M>=k^40` and `y>k^2`.
Each actual term
`M-jQm`, `0<=j<k`, exceeds `y`. A survivor therefore avoids every
prime of `P` at every one of the positions `j=1,...,t`.

For a given `p in P`, the bad residue classes are

    m = M (jQ)^(-1) mod p,  1<=j<=t.

For all large `k`, `p<M`, so the primality of `M` ensures these are
exactly `t` distinct residues. Let `A_p` be that event, and write

    mu=t sum_{p in P} 1/p,  V=product_{p in P}(1-t/p).

Mertens' theorem gives `mu=(log 2+o(1))t`; in particular, for all
sufficiently large `k`,

    0.68t <= mu <= 0.70t,  V<=exp(-mu)<=exp(-0.68t).     (2)

Even-order Bonferroni gives an upper bound for the count avoiding all
`A_p` by the inclusion-exclusion sum through degree `r`. For a subset
`S subset P` of size `s`, CRT supplies exactly `t^s` bad residue
classes modulo `product_{p in S}p`. Thus their count in `1<=m<=B` is

    B product_{p in S}(t/p) + O(t^s),                      (3)

with an absolute error constant. The corresponding full product is
`V`; the absolute tail of the product expansion is at most

    sum_{s>r} mu^s/s! <= exp(-2t)                          (4)

for all sufficiently large `k`. For example, use `mu<=0.70t`,
`r=4t`, and the factorial bound to dominate the tail by a geometric
series with sum at most `2(e*0.70/4)^(4t)<=exp(-2t)` for `t>=2`.

The sum of the interval errors in (3) is at most

    E <= sum_{s<=r} binom(|P|,s)t^s
      <= (r+1)(t |P|)^r
      <= B^0.63,                                            (5)

because `|P|<=k^2`, `t<=k`, and `r=4t`. More precisely,
`log E<=0.6 log B+log(r+1)`; the remaining term is at most
`0.03 log B` uniformly, using `B>=k^40` and `r=O_C(k/log k)`.
Combining
(2)--(5),

    T/B <= exp(-0.68t)+exp(-2t)+B^(-0.37).

Since `x<t+1` and `t>=2`, the first term is at most
`exp(0.5-0.18t) exp(-x/2)<=exp(0.14) exp(-x/2)`. The second term
is at most `exp(-2.5) exp(-x/2)`, and the third is `o(exp(-x/2))`
uniformly as `k` grows, because `B>=k^40`. Their sum is less than
`3 exp(-x/2)` for all sufficiently large `k`, proving (1).

## Exact limitation and next test

This argument uses the shared variable `m` in the CRT calculation for
the chosen progression positions; it does not assume independent
values on the incomplete interval. The proof has only polynomially
bounded primes, but it truncates inclusion-exclusion well before the
full `k` positions. Its error is controlled by the number of residue
classes. In the target regime `B=exp(Theta(k))`, (1) still allows
exponentially many survivors: `B exp(-Omega(k/log k))` need not be
less than one. Thus it does not settle Erdős 200.

A concrete stronger test would be to improve this direct CRT error or
recover cancellation between its terms enough to replace the
`exp(-Omega(k/log k))` relative saving by a saving stronger than `1/B`.
The calculation above does not prove that improvement impossible;
its own absolute-error estimate cannot supply it.
