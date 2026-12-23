# Exact high-prime correlations on the actual endpoint interval

**Status.** Partial observation by the analytic agent, 23 December 2026;
not independently blind reviewed or formally checked. It is a rigorous
countertest to a period-independence heuristic, not an upper bound for
the prime-progression survivor count and not a solution of Erdős 200.
The endpoint arithmetic and open obstruction are recorded in
`docs/erdos-200-session-2026-12-23.md`.

## Setup and zero intersection

Fix `C>1` and `1/2<theta<1`. Let `M` be prime with `M<=exp(Ck)`, put

    Q=product_{p<=k} p,  y=M^theta,
    B=floor((M-floor(y)-1)/((k-1)Q)),
    n_j(m)=M-jQm,  0<=j<k,  1<=m<=B,
    H={p prime: sqrt(M)<p<=y}.

Only `B>=1` is of interest. Then all `n_j(m)` lie in `(y,M]`.
For all sufficiently large `k`, `B>=1` implies `M>= (k-1)Q`, so
`sqrt(M)>k`. For fixed `1<=j<k`, define

    X_{j,p}(m)=1 if p divides n_j(m), else 0.

Every distinct pair `p,q in H` has `pq>M`. Since both divide the
*same* positive integer `n_j(m)<=M`,

    X_{j,p}(m) X_{j,q}(m) = 0                           (1)

for every actual `m`. In particular `pq>M>B`: this is an exact
statement about two-prime conductors greater than the interval length.
The common difference variable is essential; it makes both divisibility
conditions refer to the same term of the progression.

The residue classes themselves are ordinary CRT classes: because
`p,q>k`, `p,q<M`, and `M` is prime, there is exactly one solution to
`X_{j,p}=1` modulo `p` and exactly one to `X_{j,q}=1` modulo `q`.
Thus their product has full-period mean `1/(pq)`. Nevertheless (1)
shows its sum on the actual initial interval is zero. Let

    mu_H=sum_{p in H} 1/p,  sigma_H=sum_{p in H} 1/p^2.

Uniformly for `B>=1` and `M<=exp(Ck)`, Mertens' theorem gives
`mu_H=log(2 theta)+o(1)` and `sigma_H=o(1)`. Hence, for ordered
pairs of distinct primes,

    sum_{p!=q in H} (sum_{m=1}^B X_{j,p}(m) X_{j,q}(m) - B/(pq))
      = -B(mu_H^2-sigma_H)
      = -B[(log(2 theta))^2+o(1)].                        (2)

This is a relative order-one failure of replacing the grouped actual
pair counts by their full-period expectations. It is not a comparison
of two independently varying progression terms, and it is not the
exact-support Fourier sum for the full sieve.

There are infinitely many nonempty endpoint instances: choose any
fixed `1<c<C` and, by Bertrand's postulate, a prime
`M in [exp(ck),2exp(ck)]`. The prime number theorem gives
`log Q=(1+o(1))k`, so eventually `B>=1` and `M<=exp(Ck)`.

For a centered version, write `N_{j,p}=sum_{m<=B} X_{j,p}(m)`.
Expanding (1) gives the exact identity

    sum_{p!=q in H} sum_{m<=B} (X_{j,p}-1/p)(X_{j,q}-1/q)
      = -2 sum_{p in H} N_{j,p}(mu_H-1/p)
        + B(mu_H^2-sigma_H).                              (3)

Neither (2) nor (3) alone bounds the full signed endpoint remainder.

## Lower-sieve weighting and the square-root limitation

Let `k<z<sqrt(M)` and

    F_z(m)=product_{k<p<=z} f_p(m),
    f_p(m)=1 if p divides none of n_0(m),...,n_(k-1)(m).

Multiplying (1) by `F_z(m)` preserves the zero intersection. If
`T_z=sum_{m<=B} F_z(m)`, then

    sum_{p!=q in H} [sum_m F_z X_{j,p} X_{j,q} - T_z/(pq)]
      = -T_z(mu_H^2-sigma_H).                             (4)

The subtracted term in (4) is a *conditional benchmark based on the
actual lower-sieve count*. It is not a claim that `T_z` equals its
complete-period expectation. Nor does (4) give a useful upper bound on
`T_z` or on the survivor count. The lower mask can be nonzero with a
high prime dividing a term: for example `k=3`, `Q=6`, `M=139`,
`theta=3/4`, `z=5`, and `m=1` give `(n_0,n_1,n_2)=(139,133,127)`.
Here all three terms exceed `y`, none is divisible by 5, and
`19>sqrt(139)` divides `133`. This example is finite, not an
asymptotic construction.

If the lower sieve instead extends all the way to `sqrt(M)`, its
survivors are already prime because each term exceeds `y>sqrt(M)` and
has no prime divisor at most `k`. Every high `X_{j,p}` then vanishes.
This case is the exact rank-one/circularity observation supplied by the
host; it cannot be used to prove the desired survivor bound.

## A semiprime reformulation below the square root

Fix `a` with `max(1/3,1-theta)<a<1/2` and set `z=M^a`. If
`F_z(m)=1`, every `n_j(m)` has all prime factors greater than `z`.
Since `n_j<=M`, it has at most two prime factors counted with
multiplicity. Every composite `n_j=pq` has both `p,q<=y`: otherwise
one factor is `>y` and the other is `<M/y<z`. Because `n_j>y`, the
remaining possibility is that `n_j` is prime.

For `1<=j<k`, define the semiprime indicator

    S_j(m)=sum_{z<p<=q<=y, p,q prime} 1_{n_j(m)=pq}.

On `F_z=1`, each `S_j` is either zero or one and equals one precisely
when `n_j` is composite. Thus the exact survivor count is

    sum_{m<=B} F_z(m) product_{j=1}^{k-1} (1-S_j(m)).      (5)

The square case `p=q` is included. Each semiprime relation also has the
affine form `pq+jQm=M`. The terms `n_0,...,n_(k-1)` are pairwise
coprime: no prime `p<=k` divides any term, and if `p>k` divides
`n_i,n_j` with `i!=j`, then it divides `(j-i)Qm`, so `p|m` and hence
`p|M`, impossible since each term is below `M` for positive index and
`n_0=M`. Thus different semiprime positions use disjoint prime factors.
Nevertheless no estimate here controls the simultaneous
relations or their complement. In particular, (5) is an exact
reformulation rather than an independent upper bound. The concrete next
test is to obtain a signed, uniform estimate for these relations with
their common `m`, or a lower bound excluding the case where every
`S_j` vanishes, without replacing the initial interval by a full CRT
period.

## Square terms are rare relative to the interval

**Separate unreviewed proposition.** Fix `eta>0` and `C>1+eta`.
Uniformly for prime `M` with `exp((1+eta)k)<=M<=exp(Ck)`, the number
of actual `m` for which any `n_j(m)`, `1<=j<k`, is a perfect square is
at most

    exp(O(k/log k)) (k + sqrt(M) log k/Q).                 (6)

Indeed, for fixed `j`, a square `n_j(m)=s^2` gives
`s^2 congruent to M mod jQ` and `s<=sqrt(M)`. Since `M` is a prime
larger than `k`, it is coprime to `jQ`. The congruence has at most
`2^(omega(jQ)+1)` roots modulo `jQ`: there are at most two roots per
odd prime power and at most four at the power of two. All prime factors
of `j` are already in `Q`, so `omega(jQ)=pi(k)=O(k/log k)`. Each
root class contains at most `1+sqrt(M)/(jQ)` positive integers `s`,
and each `s` determines at most one `m`. Summing over `j` proves (6).

The host observed a sharper exact endpoint classification: if any odd
prime `ell<=k` has Legendre symbol `(M/ell)=-1`, then there are no
square terms at all, because a square `s^2=M-jQm` would make `M` a
quadratic residue modulo `ell`. This condition does not imply the
absence of a prime progression.

Since `theta<1` is fixed and `log Q=(1+o(1))k`, we also have
`B>=M/(3kQ)` uniformly for large `k`. Therefore the ratio of (6) to
`B` is at most

    exp(O(k/log k)) [k^2 Q/M + k sqrt(M)^(-1) log k]
      = exp(-Omega_eta(k)).

The structural agent observed that this proof controls all integer
squares, not only squares of primes. This removes the square-semiprime
exception for a density-one set of
actual differences. It is a relative bound, not an absolute `o(1)`
count, so an exceptional prime progression cannot be excluded on its
basis. It also does not estimate the simultaneous products in (5).
