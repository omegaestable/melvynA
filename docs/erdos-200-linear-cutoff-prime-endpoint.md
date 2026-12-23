# Many prime-endpoint progressions rough to a linear cutoff

**Status and provenance.** This is an elementary strengthening by the
structural agent of the linear-cutoff counterexample in
`docs/erdos-200-local-obstruction.md`, which was supplied by the
literature agent. It has not had blind review and does not resolve
Erdős 200. It retains an actual prime endpoint, actual common differences,
and exponentially many candidate differences.

Fix `1<lambda<c<C` and `0<theta<1`. For every sufficiently large `k`,
choose a prime `M` with `exp(ck)<=M<=2 exp(ck)`. Put

    Q = product_{p<=k} p,        D = product_{p<=lambda k} p,
    R = D/Q,                     y = M^theta,
    B = floor((M-floor(y)-1)/((k-1)Q)).

For each integer `t` with `1<=t<=floor(B/R)`, the `k` integers

    n_j(t)=M-jDt,    0<=j<k,                                  (1)

form a nonconstant arithmetic progression with prime endpoint `M` and
all terms in `(y,M]`. Every prime `p<=lambda k` divides `D`, so no such
prime divides a term of (1): `M` is prime and exceeds `lambda k`. The
terms are pairwise coprime. Indeed, if a prime `p` divided two distinct
terms, then `p|(j-i)Dt`. If `p<=k`, it divides `D` but not `M`, a
contradiction. If `p>k`, it cannot divide `j-i`, hence it divides `Dt`
and then also `M`. Since `p=M` cannot divide any positive term below
`M`, this is also impossible.

The prime number theorem gives `log D=(lambda+o(1))k`, while
`log M=ck+O(1)` and `y/M=o(1)`. Thus

    floor(B/R)=exp((c-lambda+o(1))k).                         (2)

In particular, these are exponentially many distinct actual positive
differences `m=Rt` in the standard endpoint interval. Bertrand's
postulate supplies the prime `M`, and the assumption `c<C` ensures
`M<=exp(Ck)` for all large `k`.

Consequently no uniform assertion that *every* actual positive
difference has a bad prime in `(k,lambda k]` can hold when `lambda<C`.
Nor can one exclude all the endpoint candidates using only divisibility
by primes up to `lambda k`. This is a counterexample to those stronger
claims, not to the original problem: the primality of the other terms
and the absence of factors above `lambda k` are not established.

## Whole-square terms are rare in this family

For all but an exponentially small fraction of the values of `t` in
(2), no term `n_j(t)`, `1<=j<k`, is a perfect square. To see this, if
`M-jDt=x^2` then

    x^2 = M (mod jD),       1<=x<=sqrt(M).

The prime `M` is coprime to `jD`. Every prime factor of `j` occurs in
`D`, so `omega(jD)=pi(lambda k)=O_lambda(k/log k)`. The number of roots
of this congruence modulo `jD` is at most `2^(omega(jD)+1)`: there are
at most two roots at each odd prime power and at most four at the power
of two. Each root class has at most `1+sqrt(M)/(jD)` representatives in
the indicated range, and a representative determines at most one `t`.
Summing over `j` bounds the number of exceptional `t` by

    exp(O_lambda(k/log k)) (k+sqrt(M) log k/D).                (3)

Since `floor(B/R)` is at least a constant multiple of `M/(kD)`, the
ratio of (3) to the family size is at most

    exp(O_lambda(k/log k)) [k^2 D/M+k log k/sqrt(M)]
      = exp(-Omega(k)).

The constants may depend on the fixed parameters. The statement rules
out whole-square terms for most of this family; it does not say that
the terms are squarefree, prime, or free of large prime-power factors.
