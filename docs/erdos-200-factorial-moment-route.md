# A growing factorial-moment route to the endpoint exclusion

**Status.** New conditional route by the analytic agent, 23 December
2026. The proposed growing-tuple estimate below is not proved or
reviewed; no solution of Erdős 200 is claimed. The exact problem and
previous endpoint reductions are in `docs/erdos-200-session-2026-12-23.md`.

Fix `C_0>1` and `1/2<theta<1`. For a prime `M<=exp(C_0 k)`, put

    Q=product_{p<=k}p,
    B=floor((M-floor(M^theta)-1)/((k-1)Q)),
    n_j(m)=M-jQm,  1<=j<k,  1<=m<=B,
    A_M(m)=#{1<=j<k: n_j(m) is prime}.

When `B<1` there is nothing to count. Otherwise all `n_j>M^theta` and
the prime number theorem gives the uniform upper bound

    log B <= (C_0-1+o(1))k.                               (1)

## A sufficient quantitative lemma

Fix `0<=lambda<1`, choose any fixed
`a>(C_0-1)/(1-lambda)`, and set `r=ceil(a k/log k)`. A specific
sufficient statement is the following unproved lemma: for some fixed
`C_1` and all admitted prime endpoints uniformly,

    sum_{m=1}^B binom(A_M(m),r)
      <= B binom(k-1,r) (C_1 log k/k)^r
                  exp(lambda r log r+o(k)).               (2)

The `o(k)` must be uniform in `M`. This is a growing-dimensional
prime-tuple bound averaged over all `r`-subsets of the `k-1` affine
positions. It is not assumed here and is much stronger than a bound
for one fixed tuple.

To see the implication, let `T` count actual prime progressions in
the endpoint slice. Every such `m` contributes exactly
`binom(k-1,r)` to the left side of (2). Therefore

    T <= B (C_1 log k/k)^r exp(lambda r log r+o(k))
      <= exp(-[(1-lambda)a-(C_0-1)+o(1)]k) < 1.          (3)

The last exponent is negative by the choice of `a`, so integrality
would give `T=0`. If such a lemma held for every fixed `C_0>1`, the
standard endpoint reduction would then settle Erdős 200. A
factorial-size loss `exp((1+o(1))r log r)` does not
supply this implication, but any fixed subfactorial exponent
`lambda<1` leaves enough room by increasing `a`.

## The singular series does not supply the missing loss

For any selected set `J subset {1,...,k-1}` with `|J|=r`, consider
the usual local singular-series factors for the linear forms
`M-jQm`, `j in J`, as functions of the common variable `m`.
For `p<=k`, all forms are nonzero constants modulo `p`, because
`p|Q` and `M` is a larger prime. For `p>k`, `p!=M`, every `jQ` is
invertible and the `r` forbidden residues are distinct. At `p=M` all
roots coincide at zero. Consequently the singular series is

    S_J = (Q/phi(Q))^r (1-1/M)^(1-r)
          product_{p>k, p!=M} (1-r/p)/(1-1/p)^r.           (4)

The infinite product converges for each `k`. Bernoulli's inequality
gives `(1-r/p)/(1-1/p)^r<=1` because `r<k<p`. Mertens and `M>k`
therefore imply uniformly in `J`

    S_J <= (C_2 log k)^r exp(o(k)).                        (5)

The correction at `p=M` is in fact `exp(O(r/M))`. Thus the local
singular series does not by itself force a factorial dimension loss.
This observation does not prove (2): bounding the incomplete
`m`-interval and its remainders at `r~k/log k` remains the obstacle.

## Two stress tests and the remaining gap

The lemma must exploit the actual positive interval. If the same
upper bound were asserted uniformly over its translations, take an
interval of length `B` containing `m=0`. There every form equals the
prime `M`, so the left side is at least `binom(k-1,r)`. For the chosen
`a`, the right side of (2) is eventually strictly smaller than that
quantity by the calculation in (3). Thus such a translation-uniform
version is false whenever it is applied with the same endpoint and
parameters.

The proposed bound is also deliberately strong in very short slices:
in fact `log binom(k-1,r)=o(k)`, so for the chosen parameters the
*entire unnormalized right side* of (2) is `o(1)` for every admitted
`B`. It would therefore force `A_M(m)<r` for every actual `m`, not
merely exclude all `k-1` prime terms. It is not known here whether
that stronger statement is true.

There is a serious heuristic warning, not an unconditional
counterexample. Take `C_0=3/2`, `lambda=0`, `a=3/4`, and a fixed
choice of `r` indices from the first half of `{1,...,k-1}`. In a
subinterval of `[L,2L]` of length comparable with `L`, where
`L=(k-1)Q`, the endpoint has `B=1`, and all the selected terms are
comparable with `L`. A growing-order Hardy--Littlewood prime-tuple
heuristic predicts about

    L S_J/(log L)^(r+1)=exp((1-a+o(1))k)

prime endpoints for which all those selected terms are prime. Here
the `r+1` forms are viewed as functions of the endpoint `M`; their
singular series has logarithm `r log log k+o(k)`: primes `p<=k`
contribute `(Q/phi(Q))^r`, and for `p>k` the total logarithmic
correction is `O(r^2/(k log k))=o(k)`. This heuristic prediction
would contradict (2), but no prime-tuple theorem of the required
growing order is established here. It makes (2) a doubtful and
potentially overstrong target, not a justified conjecture.

A test restricted to
`B>=exp(eta k)` would leave the subexponential `B` range unresolved;
an averaged result over `M` likewise would not exclude a single
exceptional endpoint. A meaningful next step is either to prove (2)
with all the displayed quantifiers, or to exhibit an infinite family
of admitted positive slices violating it. Fixed-order tuple estimates
and the local bound (5) alone do neither. A subsequent
[source-checked application](erdos-200-uniform-sieve-endpoint.md) shows
that a uniform sieve theorem does reach order `r~a k/log k` for small
enough `a` in exponentially long slices, but its `r!` loss cancels the
leading saving needed here. The theorem does not cover `B=1`.
