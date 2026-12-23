# Redundant high-prime support has rank one

**Frozen candidate, 23 December 2026.** The host proposed the identity;
the structural agent independently checked it and wrote this proof. It is
a partial diagnostic for the prime-endpoint formulation of Erdős 200,
not a proof of that problem. Both independent reports in combined audit
`5997f13b283f472d` reconstructed the same identity without locating a
flaw, but their overall dispositions were pass and uncertain; the combined
audit is disputed and does not provide two passing verdicts.

Fix constants `C>1` and `1/2<theta<1`. Let `k` grow and let `M` be a
prime with `M<=exp(Ck)`. Put

    Q = product_{p<=k} p,       y = M^theta,
    B = floor((M-floor(y)-1)/((k-1)Q)).

Only `B>=1` is nonvacuous. For `0<=j<k` and `1<=m<=B`, set
`n_j(m)=M-jQm`. Then `y<n_j(m)<=M`. Define

    L = {p prime : k<p<=sqrt(M)},
    H = {p prime : sqrt(M)<p<=y},
    f_p(m) = 1 if p divides none of n_0(m),...,n_{k-1}(m), else 0,
    beta_p = (k-1)/p,         rho_p = 1-beta_p,
    F_L(m) = product_{p in L} f_p(m),
    T = sum_{1<=m<=B} F_L(m).

For all sufficiently large `k` with `B>=1`, `M>k` and `sqrt(M)>k`.
For each `k<p<=y`, the forbidden residue classes of `m` modulo `p`
are `M(jQ)^{-1}` for `1<=j<k`: they are distinct and nonzero. Hence
`rho_p` is the local period mean of `f_p`. Empty products equal one.

For any family `A` of subsets of `H`, define its **grouped interval
contribution** by retaining the exact high support in `A`, but summing
all low-prime support choices before taking the interval sum:

    E(A) = sum_{m=1}^B F_L(m)
           sum_{S in A} [product_{p in S}(f_p(m)-rho_p)]
                          [product_{p in H\S} rho_p].

All products and sums are finite. The choice `A={S}` is a single exact
high support with arbitrary low support; `A=2^H` is the full sieve.

## Exact identity

For every family `A`, with no asymptotic restriction on the family,

    E(A) = T sum_{S in A} product_{p in S} beta_p
                         product_{p in H\S} rho_p.           (1)

Indeed, primes `p<=k` divide no `n_j(m)`: since `p|Q` and `M>k` is
prime, `n_j(m)=M (mod p)` is nonzero. If `F_L(m)=1`, none of the
terms has a prime divisor at most `sqrt(M)`. Every composite integer at
most `M` has such a divisor, so all `n_j(m)` are prime. Since every term
is greater than `y`, no prime in `H` divides any term. Thus `f_p(m)=1`
and `f_p(m)-rho_p=beta_p` for every `p in H` at such `m`. If
`F_L(m)=0`, that summand vanishes. This proves (1).

The weights on the right of (1) form the distribution of a random
subset of `H` with independent inclusion probabilities `beta_p`.
In particular `E(2^H)=T`, and the full product `F_L product_H f_p`
equals `F_L` pointwise on the interval. The latter also counts the
prime progressions represented by the endpoint and difference range.

## Central-shell consequence

Let `X_H` be the cardinality of that independent random subset, and put
`mu_H=E X_H`. Uniformly over the stated endpoints with `B>=1`,

    mu_H = sum_{p in H} (k-1)/p
         = (log(2 theta)+o(1)) k,                              (2)
    Var(X_H) = sum_{p in H} beta_p(1-beta_p) <= mu_H.

For (2), the prime number theorem gives `log Q=(1+o(1))k`; `B>=1`
implies `M>(k-1)Q`, so `log M>= (1+o(1))k`. Mertens' theorem yields
`sum_{sqrt(M)<p<=M^theta} 1/p = log(2 theta)+o(1)`, uniformly as
`k` grows. Since `theta>1/2` is fixed, `mu_H` is a positive constant
times `k` asymptotically.

Let `A_k` consist of subsets `S` with
`||S|-mu_H|<=mu_H^(2/3)`. By Chebyshev's inequality,

    P(X_H outside this window) <= mu_H^(-1/3) = O(k^(-1/3)).

Writing `w_k=P(X_H is in the window)`, we have `w_k=1-o(1)` uniformly,
and (1) gives `E(A_k)=w_k T` with `T` a nonnegative integer. Therefore,
uniformly over the same endpoint range, each of the following is
equivalent to eventual exclusion `T=0`:

* `E(A_k)=o(1)`; or
* `E(A_k)<=1-delta` eventually for any fixed `delta` in `(0,1)`.

The reverse implications follow immediately from `T=0`. For the forward
implications, `w_k` is eventually greater than `1-delta` and also tends
to one, so either bound rules out every integer `T>=1`. A bare strict
bound `E(A_k)<1` is insufficient: if `T=1` and `w_k<1`, it still holds.

## Scope

The rank-one statement relies on first summing **all** low-prime support
choices. An individual full exact-support contribution, or a partial
low-support grouping, need not be nonnegative and is not covered by
(1). The identity gives no independent upper bound for the unknown `T`.
In particular, a proof that the central shell is `o(1)` would already
prove exclusion in this endpoint range; the identity itself does not
provide that proof. No claim of solving Erdős 200 is made.
