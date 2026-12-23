# A parity countermodel for the prime-or-semiprime reduction

**Status and provenance.** The structural agent developed this candidate
on 23 December 2026 from the prime-or-semiprime observation discussed with
the host. Blind audit `c008d2a1c32b4369` gave two uncertain verdicts,
although both reports reconstructed the proof and identified no material
mathematical gap. One report's suggested numerical check wrote `2^(dk)`
where the family size is `2^(d-1)`; the construction and the exponent
comparison below use the latter. This remains a disputed candidate, not a
two-pass reviewed result. It is an elementary
countermodel to a class of shortcuts, not a counterexample to Erdős 200.

Fix `C>1`, `1/2<theta<1`, and

    max(1/3, 1-theta) < a < 1/2.

For a prime endpoint `M`, write `y=M^theta`, `z=M^a`,
`Q=product_{p<=k}p`, and

    B=floor((M-floor(y)-1)/((k-1)Q)).

In the actual endpoint problem, the terms are `n_j=M-jQm`,
`0<=j<k`, and lie in `(y,M]`. If no prime at most `z` divides any
term, then each composite term is a product of exactly two primes,
counting multiplicity, and both factors lie in `(z,y]`. Indeed, three
factors greater than `z` have product greater than `M`, since `3a>1`.
A factor greater than `y` in a composite would have a cofactor greater
than `z`, contradicting `a+theta>1`. Further, a prime in `(z,y]`
divides at most one actual term: a common divisor of two terms would
divide `(j-i)Qm`, and then `m` and `M`, which is impossible for a
prime smaller than `M`. All sufficiently large `k` are understood.

## Countermodel

Choose any fixed `c` and `gamma` with

    1<c<C,       0<gamma<min(1,(c-1)/log 2).

For every sufficiently large `k`, there are a prime endpoint `M` with
`exp(ck)<=M<=2 exp(ck)` and two families `V_even`, `V_odd` of ordered
`k`-tuples satisfying all of the following:

1. Each family has `2^(d-1)<=B` members, where `d=floor(gamma k)`.
2. Every tuple has first entry `M`, is strictly decreasing, has all
   entries in `(y,M]`, and has pairwise coprime entries.
3. No entry has a prime factor at most `z`. Each nonprime entry is a
   product of exactly two distinct primes in `(z,y]`; no such prime
   divides two different entries.
4. For every function depending on fewer than `d` of the positions
   `1,...,k-1`, its sum over `V_even` equals its sum over `V_odd`.
   The function may also depend on the common endpoint `M` and on the
   position indices. The equality also holds for any finite sum of such
   functions, even if different summands use different position sets.
5. `V_even` contains exactly one all-prime tuple, whereas `V_odd`
   contains none.

These are **not asserted to be arithmetic progressions**, nor are they
assigned distinct actual differences `m` in `[1,B]`. The model preserves
the numerical interval, ordering, prime/semiprime classification,
pairwise coprimality, endpoint and total-size bound, but deliberately
omits the essential equations `n_j=M-jQm` and their joint residue
constraints. Thus (4)--(5) show that those preserved properties and
statistics involving fewer than `d` positions alone cannot distinguish
existence from nonexistence of an all-prime tuple in this model. They do
not show that any such indistinguishability holds for actual progressions.

## Construction and proof

Bertrand's postulate supplies a prime in `[exp(ck),2 exp(ck)]` after
rounding the left endpoint; an inconsequential additive constant in the
upper bound suffices. Consequently `log M=ck+o(k)` and `M<=exp(Ck)` for
all sufficiently large `k`. The prime number theorem gives
`log Q=k+o(k)`. Because `theta<1`,

    log B=(c-1+o(1))k.                                      (1)

Choose fixed exponents

    ell=max(a,theta/2),      ell<b_minus<b_plus<1/2,
    Delta=b_plus-b_minus>0,
    b_j=b_plus-Delta j/k                   (1<=j<k),

and choose a fixed `epsilon>0` such that
`log(1+epsilon)<c Delta`. For all large `k`, define

    I_j=(M^(2b_j), (1+epsilon)^2 M^(2b_j)).

Since `M^(Delta/k)>1+epsilon`, these intervals are pairwise disjoint
and strictly decrease with `j`. Also `I_j` lies in `(y,M)` for all
large `k`: uniformly `2b_j>theta` and `2b_j<1` with fixed margins.

The prime number theorem ensures that each fixed-ratio interval
`(M^b_j,(1+epsilon)M^b_j)` contains at least two primes, uniformly in
`j`, and each `I_j` contains a prime. Choose distinct primes
`q_j, q'_j` in the former interval and `r_j` in `I_j`. The
prime-factor intervals are also disjoint across `j`, by the same
separation inequality. Thus all `q_j,q'_j` are distinct and lie in
`(z,y]`, while all `r_j` are distinct and exceed `y`. Moreover,

    q_j q'_j in I_j.                                         (2)

For each subset `A` of `{1,...,d}`, form a tuple with first entry `M`
and, for `1<=j<k`,

    n_j(A) = q_j q'_j   if j belongs to A,
             r_j        otherwise.

The intervals `I_j` and (2) ensure strict decrease regardless of `A`.
The chosen prime factors are distinct, so the entries are pairwise
coprime and satisfy the other arithmetic properties in (2)--(3).
Let `V_even` consist of the tuples with `|A|` even, and `V_odd` those
with `|A|` odd. Both families have `2^(d-1)` members. By (1) and
`gamma log 2<c-1`, this is at most `B` for all sufficiently large `k`.

To prove (4), fix any proper subset `J` of the `d` variable positions.
For every prescribed membership pattern on `J`, the remaining positions
have equally many even and odd completions: toggling any one remaining
position pairs the two sets. Thus the two families have identical
multiplicities for every projection onto `J`; fixed positions beyond
`d` add no information. Summing any function of fewer than `d`
positions yields the same total in the two families. Finally, the tuple
is all-prime exactly when `A` is empty, which establishes (5).

## Consequence for the proposed approach

In the actual arithmetic-progression problem, the semiprime fact is a
valid classification after low sieving, and the number of bad high
primes is `2c-s`, where `c` is the number of composite terms and `s` the
number that are prime squares. The countermodel even has `s=0`. It
shows that bounding or classifying each position separately, or combining
statistics supported on fewer than `gamma k` positions without using
the joint progression equations, cannot by itself exclude a survivor.
Any successful argument must use more information, such as correlations
forced by the common difference and endpoint. No claim about the true
prime-progression count follows from the model.

A finite instance with three variable positions is checked in
`tests/test_erdos200.py`. It checks the projection identity, ordering,
coprimality and prime choices, but does not prove the asymptotic claim.
