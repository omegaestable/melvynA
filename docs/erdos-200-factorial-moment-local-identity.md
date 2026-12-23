# Exact offset averaging for a truncated factorial moment

**Status.** New elementary diagnostic by the structural agent, 23
December 2026. It has not had independent blind review or formal
verification. It concerns the factorial-moment approach; it neither
proves nor disproves its unproved growing-tuple lemma, and does not
resolve Erdős 200.

Let `k>=2`, `Q=product_{p<=k}p`, and let `M>k` be prime. Take a
finite set `S` of primes `p>k`, none equal to `M`, and put
`q=product_{p in S}p`. For `m mod q` let `A_q(m)` be the number of
indices `j` in `{1,...,k-1}` for which `M-jQm` is indivisible by
every prime in `S`. Empty products equal one. For any `0<=r<=k-1`,

    (1/q) sum_{m mod q} binom(A_q(m),r)
      = binom(k-1,r) product_{p in S}(1-r/p).                (1)

Indeed, for each `r`-element set `J` of indices, the terms indexed by
`J` avoid a given `p` precisely when `m` avoids the `r` residues
`M(jQ)^(-1) mod p`, `j in J`. They are distinct because `p>k` and
nonzero because `p!=M`. CRT gives the complete-period density
`product_{p in S}(1-r/p)` for **every** `J`. Summing over `J` gives
(1). Thus averaging over offsets yields no additional complete-period
local-factor saving: the individual local densities are already
identical for all `r`-sets.

An exact finite check of (1) is included in `tests/test_erdos200.py`.
It checks the identity for one small instance and does not establish the
asymptotic claim below.

## Fixed polynomial prime range

Fix `D>1` and `a>0`, let `r=ceil(a k/log k)`, and let `S` be the
primes in `(k,k^D]`. For an endpoint in the usual nonempty slice,
`B>=1` implies `M>k^D` for large `k`, so `M` is not in `S`. Mertens'
theorem and the prime number theorem give

    sum_{k<p<=k^D} 1/p = log D+o(1),
    sum_{p>k} 1/p^2 = O(1/(k log k)).

Since `r=o(k)`, expanding the logarithm yields

    product_{k<p<=k^D}(1-r/p)
      = exp(-(a log D+o(1))k/log k).                         (2)

Suppose additionally that the actual positive-difference interval
has `B>=exp(eta k)` for a fixed `eta>0`. Even the formal
complete-period main term, normalized by `binom(k-1,r)`, is then

    B product_{k<p<=k^D}(1-r/p)
      >= exp(eta k-O(k/log k)),                              (3)

which grows exponentially. Thus fixed polynomial prime ranges and
their exact full-period local densities do not, by themselves, give
the `exp(-Omega(k))` normalized saving needed to force a survivor
count below one on such an interval.

## Limitation

Equation (1) is an exact **full CRT-period average**, not an upper or
lower bound for the actual interval `1<=m<=B`; that interval is far
shorter than the complete period in the relevant regime. In particular,
it neither supplies nor rules out cancellation from the shared affine
variable, larger prime ranges, nonperiodic weights, or the actual prime
condition. The point `m=0` has `A_q(0)=k-1`, illustrating why a bound
uniform over all translations of the short interval cannot simply be
substituted for the required positive-interval estimate. No inference
about existence or nonexistence of a prime progression follows.
