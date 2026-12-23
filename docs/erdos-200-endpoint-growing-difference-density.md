# Prime endpoints with a subexponential range of differences

**Status.** New candidate, 23 December 2026. The host proposed the
extension of the one-difference density argument; the analytic agent
added the endpoint denominator and divisor-weight average below. It
has not had formal verification or a novelty assessment; its blind audit
is disputed, as recorded below.
It is a relative density result, not an exclusion of a single prime
progression and not a solution of Erdős 200. The fixed-one-difference
argument and fixed-A prime-band density were reviewed in audit
`f87c958efd954fef`; see `docs/erdos-200-b1-endpoint-density.md` for
its frozen hash and review qualifications. This new extension does
not inherit those reviews.

Blind audit `bfb7ae5b742840d6` is **disputed**: DeepSeek V4.1 Flash
returned uncertain and Inkling 2 Small passed. Both reports reconstructed
the argument without identifying an actual gap. One passing report
incorrectly described all `jQm` residues as nonzero: the `j=0` residue
is zero. The proof correctly counts all `k` distinct residues, including
zero. Each low-effort request had a 24,576-token output ceiling; actual
monetary cost is unknown. The audited mathematical packet has SHA-256
`7ee59c1334b776e6f4e6996295526d5e9cf3087ef4399c96c91ee42e97f46a67`.
The source candidate file SHA-256 is
`414c37b3bf33201aff3b965cb9dea66bca63ab8a9adfadd85f5bea265f126d56`.

Fix `1/2<theta<1`. For each `k`, let `K=K(k)>=1` be an integer and
define

    Q=product_{p<=k}p,  L=(k-1)Q,
    B(M)=floor((M-floor(M^theta)-1)/L).

Let `E_k(K)` be the set of prime endpoints `M` with `1<=B(M)<=K`.
Let `N_k(K)` count those for which there is some integer
`1<=m<=B(M)` such that all `k` terms `M-jQm`, `0<=j<k`, are prime.

**Candidate.** Fix `C_0>0`. Uniformly for integers
`1<=K<=exp(C_0 k/log k)`,

    |E_k(K)|=(1+o(1)) K L/log(KL).                         (1)

For every fixed `1<A<2`, with

    I(A)=A log A-(A-1)log(A-1),

the proportion satisfies

    log(N_k(K)/|E_k(K)|)
      <= log K - (I(A)+o(1)) k/log k,                      (2)

with the usual convention `log 0=-infinity`. Thus, if fixed
`0<=alpha<2log 2` and

    log K <= (alpha+o(1))k/log k,

then

    limsup (log(N_k(K)/|E_k(K)|))/(k/log k)
       <= -(2log 2-alpha).                                 (3)

Equivalently, for fixed `0<=c<2log 2` and every
`epsilon in (0,2log 2-c)`, if `log K<=c k/log k` then for all
sufficiently large `k`, uniformly over such integer `K`,

    N_k(K)/|E_k(K)|
       <= exp(-(2log 2-c-epsilon)k/log k).                 (3a)

The `o(1)` terms may depend on fixed `C_0`, `theta`, and `A`, and
are uniform in all integers `K` in that range. In
particular `log K=o(k/log k)` gives rate at most `-2log 2`. The
absolute bound remains exponentially large on the scale `exp(k)`.

## Endpoint denominator

Suppose `1<=B(M)<=K`. Then `M>L` and
`M-M^theta-1<(K+1)L`. Since `M^theta/M<=L^(theta-1)`,
`M<3(K+1)L` uniformly for large `k`. Define

    R=(3(K+1)L)^theta+2.

Consequently

    [L+R,(K+1)L] subset {M:1<=B(M)<=K}
      subset [L,(K+1)L+R].                                (4)

The inclusions are understood for integer endpoints; floors and
ceilings change only `O(1)` values. The lower inclusion follows from
`M^theta<=R-2`; the upper inclusion follows from `M<3(K+1)L`.
The prime number theorem gives `log L=(1+o(1))k`. Because
`log K=O(k/log k)`, we have `R=o(L)` uniformly and
`log((K+1)L)/log L->1`. The prime number theorem at both ends of the
sandwich, or the integral for `li`, then gives (1): the main interval
has length `KL`, and the two boundary strips have total integer
length `o(L)`, negligible even for `K=1`.

## Sieve the endpoint and average omitted primes

Fix `A in (1,2)`, and put

    P=product_{k<p<=Ak}p,  Delta=product_{k<p<=Ak}(1-k/p).

For fixed `1<=m<=K`, discard from the sieve any prime `p|m`. For every
remaining `k<p<=Ak`, the `k` endpoint residues `jQm mod p`,
`0<=j<k`, are distinct. For the endpoints counted by `N_k(K)`,
`m<=B(M)` ensures all `M-jQm>M^theta>Ak` for large `k`. If these
terms are prime, `M` avoids the stated residues. For an upper bound we
may then count all endpoints in the larger interval using only those
residue restrictions, even without imposing `m<=B(M)`. Let

    P_m=product_{k<p<=Ak,p not dividing m}p,
    Delta_m=product_{k<p<=Ak,p not dividing m}(1-k/p).

The candidate endpoints lie in `[1,3(K+1)L]`. CRT therefore bounds
their number, for this fixed `m`, by

    (3(K+1)L+P_m) Delta_m.                                (5)

The prime number theorem gives `log P=(A-1+o(1))k`, so `P=o(L)`
for fixed `A<2`. It remains to average the omitted-prime factor.
Define `g_p=k/(p-k)`; then

    Delta_m/Delta = product_{p|m,k<p<=Ak}(1+g_p).

Expanding over squarefree divisors and using `floor(K/d)<=K/d`,

    sum_{m<=K} Delta_m/Delta
      <= K product_{k<p<=Ak}(1+g_p/p)
      <= K product_{h<=floor((A-1)k)}(1+1/h)
      <= K(k+1).                                          (6)

The middle inequality uses `g_p/p=k/[p(p-k)]<=1/(p-k)` and the
last product telescopes. Summing (5) and using (6) gives

    N_k(K) <= O_A(K^2 k L Delta).                          (7)

This union can count the same endpoint more than once; that only
strengthens the upper bound. No independence between differences or
prime endpoints is assumed.

## Local density and conclusion

The density satisfies

    -log Delta=(I(A)+o(1))k/log k.                         (8)

Indeed `-log(1-k/p)=log((p/k)/(p/k-1))`. Away from `p=k`, PNT and
partial summation give the integral over `u in (1,A]`; its value is
`I(A)`. For the singular endpoint, the at most `sqrt(k)` integer
gaps `p-k<=sqrt(k)` cost `O(sqrt(k)log k)`. On dyadic gap shells
`H/2<p-k<=H`, with `sqrt(k)<=H<=delta k`, Brun--Titchmarsh gives
`O(H/log k)` primes and each logarithm is `O(log(2k/H))`. The total
for these shells is
`O(delta(1+log(1/delta))k/log k)+o(k/log k)`. Let `k` tend to
infinity and then `delta` tend to zero to obtain (8).

Divide (7) by (1). The factor `k log(KL)` costs only `O(log k)` in
the logarithm; this proves (2). Finally
`I(A)->2log 2` as `A` tends to `2` from below, giving (3) by taking
fixed `A` arbitrarily close to `2` after the `k` limit. There is no
claim of uniformity in a varying `A` or of a bound below one for
`N_k(K)`.
