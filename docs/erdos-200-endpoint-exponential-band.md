# An exponential-prime-band support tail

**Status.** New partial argument by the analytic agent, 23 December 2026.
Blind audit `5997f13b283f472d` of the frozen version is **disputed**: one
reviewer passed it and one was uncertain, although both reconstructed the
listed estimates and reported no mathematical error. Neither review is a
formal check. Subject to that limitation, it controls a
grouped sector of the fixed-prime-endpoint expansion, not the whole
large-conductor remainder and not Erdős 200. The strongest prior session
claims and their audit statuses are in `docs/erdos-200-session-2026-12-23.md`.

**Erratum to the frozen audit candidate.** In the subexponential-split
section the ordering `z_k<sqrt(M)<y` incorrectly assumes `theta>1/2`,
although the band estimates also allow `0<theta<=1/2`. The intended
ordering is `z_k<min(sqrt(M),y)`. The square-root identity at the end
separately and explicitly assumes `theta>1/2`. The original sentence is
retained below to identify the exact text sent to the reviewers.

Both review reports incorrectly described supports of exactly
`floor((1-epsilon)k)` low-band primes as lying in the uncontrolled
complement; those supports belong to the controlled low-band tail. To
illustrate a large conductor in the complement, take instead `k` low-band
primes in `(M^(a/2),M^a]` and no high-band primes. Their conductor is at
least `exp((a c_0/2+o(1))k^2)` and their low-support cardinality exceeds
both displayed cutoffs for large `k`. This corrects the reviewers'
example; it is not a bound on the complement.

Fix `C>1`, `c_0>0`, and `0<a<theta<1`. Let `M` be prime,
`exp(c_0 k)<=M<=exp(Ck)`,
`Q=product_{p<=k} p`, `y=M^theta`, and

    B = floor((M-floor(y)-1)/((k-1)Q)).

Only `B>=1` is nonvacuous. For `0<=j<k` and `1<=m<=B`, put
`n_j=M-j Q m`. Each `n_j>y` and is at most `M`. Let

    f_p(m)=1 if p divides none of n_0,...,n_(k-1), else 0,
    rho_p=1-(k-1)/p,
    H={p prime: M^a<p<=M^theta},
    L={p prime: k<p<=M^a}.

For all sufficiently large `k` in this nonempty range, `M^a>k`.
The endpoint is prime, so the forbidden residues modulo every sieve
prime `k<p<=y` are exactly `k-1` distinct nonzero values. Define
`F_L(m)=product_{p in L} f_p(m)`. For the full sieve, expand each
local factor as `f_p=rho_p+(f_p-rho_p)`. Exact support is the set of
primes at which the centered factor is selected.

**Claim.** For every fixed `C`, `a`, and `theta` as above, there are
constants `A,c>0` such that the signed sum over `1<=m<=B` of all exact
support terms with more than `A k` selected primes in `H` is at most
`exp(-c k)` in absolute value. All support choices in `L` are allowed,
and they must be summed *before* taking absolute values. The estimate is
uniform over prime `M` in the indicated range. It includes both small
and large total conductors; it is not an absolute sum of individual
exact-support contributions.

More quantitatively, any `A>0` and `R>1` satisfying

    A log R - (R-1) log(theta/a) - (1/a) log(1+R) > C-1       (1)

give this conclusion, with some `c>0`. Such constants exist: fix `R>1`
and take `A` sufficiently large.

There is a complementary uniform estimate. Fix `epsilon` in `(0,1)`.
The signed sum over the actual interval of all exact supports with at
most `(1-epsilon)k` coordinates in `L`, and arbitrary support in `H`,
is `exp(-epsilon k log k + O(k log log k))`. Constants and the point
from which the estimate holds may also depend on `c_0`. These two
claims can be combined: their union is negligible, while the remaining
support has more than `(1-epsilon)k` coordinates in `L` and at most
`A k` in `H`.

## Proof

The prime number theorem gives `log Q=(1+o(1))k`. Since `B>=1`,
`M >= (k-1) Q`, and hence `log M >= (1+o(1)) k`. This lower bound and
`log M<=Ck` give uniformly, by Mertens' theorem,

    mu_H := sum_{p in H} (k-1)/p
          = (log(theta/a)+o(1)) k.                         (2)

Also `B<=M/((k-1)Q)` yields

    log B <= (C-1+o(1)) k.                                 (3)

For any actual `m`, call a prime in `H` bad if `f_p(m)=0`. It divides
one of `n_1,...,n_(k-1)`, since `n_0=M` is prime and the sieve primes
are smaller than `M`. The product of all distinct bad primes is at most
`product_{1<=j<k} n_j <= M^(k-1)`. Every bad prime exceeds `M^a`, so

    b_H(m) <= (k-1)/a.                                     (4)

Define the exact high-band support generating polynomial

    P_m(z) = product_{p in H} (rho_p + z(f_p(m)-rho_p))
           = sum_{r>=0} c_r(m) z^r.

For good primes the factor is `1+beta_p(z-1)` with
`beta_p=(k-1)/p`; for bad primes it is `rho_p(1-z)`. Thus, for every
`R>1` and `|z|=R`, (2) and (4) imply uniformly in `m,M` that

    |P_m(z)| <= exp((R-1) mu_H) (1+R)^b_H(m)
       <= exp(k[(R-1)log(theta/a)+(1/a)log(1+R)+o(1)]).  (5)

By Cauchy's coefficient estimate and a geometric sum, with
`r_0=floor(Ak)+1`,

    |sum_{r>Ak} c_r(m)|
      <= R^(-r_0)/(1-R^(-1)) max_{|z|=R}|P_m(z)|.         (6)

Summing all lower-prime support choices exactly gives `F_L(m)`.
Since `0<=F_L(m)<=1`, the claimed grouped sum is

    sum_{m=1}^B F_L(m) sum_{r>Ak} c_r(m),

whose absolute value is bounded by (3), (5), and (6). The strict
inequality (1) supplies an exponential margin. All `o(1)` terms are
uniform for fixed `C,c_0,a,theta,R`. The lower endpoint assumption
`M>=exp(c_0 k)` already makes the Mertens estimates uniform, and the
additional `B>=1` implication displayed above gives the sharper (3).

## Low-band support tail

Let `Delta_L=product_{p in L} rho_p`. Uniformly in the endpoint range,

    log Delta_L = -k log k + k log log k + O(k).           (7)

To see this, use Mertens and `log M=Theta(k)` for the linear term;
the primes `k<p<=2k` contribute `O(k)` beyond that term by comparison
with every integer gap, while the quadratic logarithm error for
`p>2k` is `O(k/log k)`. Let `b_L(m)` count bad primes in `L`. Since
their product divides `product_{j=1}^{k-1} n_j <= M^(k-1)`,

    b_L(m) <= (k-1) log M / log k = O_C(k^2/log k).        (8)

The estimate is uniform over actual `m`. Define

    P_L,m(z)=product_{p in L} (rho_p+z(f_p(m)-rho_p))
            =sum_{r>=0} d_r(m) z^r.

On the circle `|z|=1/k`, factor out `Delta_L`. At each bad prime
`|f_p-rho_p|/rho_p=1`; at each good prime it is
`beta_p/rho_p=(k-1)/(p-k+1)`. The sum of the good ratios is at most
`O(k log k)` uniformly: for `k<p<=2k` compare with the harmonic sum
over integer gaps, and for `p>2k` use `2k sum 1/p=O(k log k)`.
Together with (8),

    max_{|z|=1/k}|P_L,m(z)|
       <= Delta_L exp(O_C(k/log k)+O(log k)).               (9)

Set `t=floor((1-epsilon)k)`. Cauchy's inequality and a geometric sum
give

    |sum_{r<=t} d_r(m)|
       <= (1-1/k)^(-1) Delta_L k^t exp(O_C(k/log k)).       (10)

Summing all high-band coordinates produces `F_H(m)=product_H f_p(m)`,
which lies in `[0,1]`. Thus (3), (7), and (10) prove the low-band
claim. This is again a signed grouping, not an estimate for the sum of
absolute values over individual supports.

The host observed a sharper radius choice. On `|z|=r_k=log k/k`, the
bad-coordinate cost is `exp(O_C(k))` and the good-coordinate cost is
`exp(O(log^2 k))`. The geometric factor is `(1-r_k)^(-1)=1+o(1)`.
Thus

    |sum_{r<=t} d_r(m)| <= Delta_L r_k^(-t) exp(O_C(k)).    (10a)

This works with the larger threshold

    t=floor(k-eta k log log k/log k),

for any fixed `eta>0`: after the interval sum the exponent is
`-eta k log log k+O(k+k(log log k)^2/log k)`, still tending to
minus infinity uniformly.

For the union, first take all supports in the high-band tail. The
remaining part of the low-band tail is the product of (10) and the
high-band partial sum `sum_{r<=Ak} c_r(m)`. The latter equals
`F_H(m)-sum_{r>Ak} c_r(m)` and has absolute value at most `1+o(1)` by
(6) and (1). This handles the intersection without an unjustified
triangle inequality over separate support terms.

## A subexponential split

For every fixed `delta>0`, one can instead split at

    z_k=exp(alpha k/log k),
    alpha > C log(3)/(delta log(2)).                        (12)

For large `k`, `k<z_k<sqrt(M)<y`. Redefine `L` as primes in
`(k,z_k]` and `H` as primes in `(z_k,y]`; the exact-support
definitions and polynomials above are otherwise unchanged. Mertens'
theorem gives uniformly

    sum_{p in H} beta_p = k log log k + O(k),               (13)
    log Delta_L = -k log k + 2k log log k + O(k).           (14)

The bad-prime product bound now gives the uniform estimate

    b_H(m) <= (C/alpha) k log k.                            (15)

Use the circle `|z|=2` in the high-band generating polynomial.
Equations (13) and (15) give

    |sum_{r>delta k log k} c_r(m)|
      <= exp(-[delta log(2)-(C/alpha)log(3)+o(1)] k log k).

Consequently the grouped high-band tail, allowing all low-band support
choices, is exponentially small on the `k log k` scale even after
summing the entire actual interval. Equation (14) replaces (7), while
(8)--(10) hold with this `L` as well; hence for every fixed
`epsilon` in `(0,1)` the grouped sector with at most `(1-epsilon)k` low-band
coordinates and arbitrary high-band support is also
`exp(-epsilon k log k+O(k log log k))`. The same union argument works.
More sharply, (10a) and (14) permit any fixed `eta>0` and the threshold
`t=floor(k-(1+eta)k log log k/log k)`. The interval contribution has
logarithm at most
`-eta k log log k+O(k+k(log log k)^2/log k)`.

The surviving complement has more than `(1-epsilon)k` low-band
coordinates and at most `delta k log k` high-band coordinates. It
still includes the dense signal at `m=0`: the latter has support
concentrated near `k log k` overall, while its high-band mean is only
`O(k log log k)`. Here `z_k<sqrt(M)`, so the square-root rank-one
identity below does not apply to `F_L`.

## What this does and does not say

The bound retains the exact signed grouping over *all* lower-prime
supports. It also sums the high-band supports of each degree before
taking absolute values. It therefore does not assert control of the
absolute sum of separate exact-support pieces, nor does it control the
complement with at most `A k` high-band coordinates. That complement
intersected with the complementary low-band range still includes
supports of size near `k log k` built mainly from smaller primes and
can contain conductors far beyond the previously controlled range.
For example, supports of exactly `t=floor((1-epsilon)k)` primes in the
band `M^{a/2}<p<=M^a` have conductor at least
`exp((a c_0/2+o(1))(1-epsilon)k^2)`, showing that the low-band estimate
includes some genuinely large-conductor groups when their coordinates
are summed in the stated way. At the excluded point `m=0` the same upper-tail
estimate holds with `b_H(0)=0`, so the result does not contradict the
known positive signal there and does not establish the required
endpoint-specific cancellation.

The next test is to retain this high-band regrouping while obtaining
an independent signed estimate for the remaining low-band expansion
on `1<=m<=B`; replacing `F_L` by its full-period mean is unjustified.

## Exact obstruction at the square-root split

The host observed the following additional identity. Suppose
`1/2<theta<1` and choose `a=1/2`. For any actual `m`, `F_L(m)=1`
forces every `n_j` to be prime: the terms are greater than
`y>sqrt(M)`, primes at most `k` do not divide them, and any composite
at most `M` has a prime divisor at most `sqrt(M)`. All these primes
are greater than `y`, so `f_p(m)=1` for every `p in H` as well.
Put `T=sum_{1<=m<=B} F_L(m)`, the target survivor count. For each
fixed `S subset H`, summing *all* low-band support choices first gives
exactly

    T product_{p in S} beta_p product_{p in H\S} rho_p.    (11)

Consequently the high-band support weights, after that grouping, are
`T` times a Bernoulli product law of mean
`(log(2 theta)+o(1))k`. In particular a fixed relative central window
has weight `1-o(1)` and its grouped interval contribution is
`(1-o(1))T`. Proving that central contribution is `o(1)`, or at most
`1-delta` for any fixed `delta>0`, is equivalent to eventual `T=0`.
A bare strict bound `<1` on that shell is not sufficient: it also holds
when `T=1` and the shell has mass strictly below one.

At this split the earlier high-support tail claim therefore follows
from an ordinary Bernoulli tail and the crude bound `T<=B`: it does not
provide a separate signed-cancellation mechanism. The low-support
projection does not sum all low supports and is not covered by (11).
