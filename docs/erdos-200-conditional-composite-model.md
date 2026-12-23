# Primitive composite progression model conditional on an anti-sieve lemma

## Status and source

The literature agent proposed this conditional application of Lemma 3.1 in A. Radomskii, *Additive complements to the primes and large gaps between Romanoff numbers*, arXiv:2610.14127v3, https://arxiv.org/html/2610.14127v3#S3. This is a recent preprint, and no independent scholarly review is asserted here. The analytic and structural agents independently checked the application; two agents also reconstructed much of the source proof without finding a concrete error. These checks are not a complete audit or independent proof of the lemma, and they are not blind reviews of this note. The original Erdős 200 question remains open.

## Exact lemma hypotheses and conclusion used

There is an absolute constant `eta > 0` such that, for sufficiently large real `x`, set `Q = product_{p <= x} p`. Given distinct integers `s_1, ..., s_m` with `|s_i| <= exp(3x)` and `1 <= m <= eta x`, and an arbitrary integer `b`, the lemma asserts that some integer `1 <= t <= exp(x)` makes each `b + Qt + s_i` divisible by a prime in the interval

    (x^6, exp(x / (log x)^5)].

The lemma asserts divisibility, not by itself that the values are positive or composite; these points are checked below. Its constant is unspecified, and no numerical value is claimed here.

## Derivation

Decrease `eta` if necessary so that `eta <= 1`. Fix a constant `B > 1/eta`. For each sufficiently large positive integer `k`, set

    x = B k,
    Q = product_{p <= x} p,
    b = 1,
    s_i = i Q,  0 <= i < k.

The number of distinct shifts is `k <= eta x`. The prime number theorem gives `log Q = theta(x) = (1+o(1))x`. Therefore `max_i |s_i| <= kQ <= exp(3x)` for sufficiently large `k`. Thus every stated lemma hypothesis holds.

Choose the least `t` in `[1, exp(x)]` satisfying the lemma. Then

    n_i = 1 + Q(t+i),  0 <= i < k,

form an arithmetic progression of positive integers with difference `Q`. For every `p <= x`, each `n_i` is `1 mod p`, so every `n_i` is `x`-rough, and therefore `k`-rough. Moreover, `gcd(n_0,Q)=1`.

The terms are pairwise coprime: for `i<j`, any common divisor divides `Q(j-i)`, but is coprime to `Q`; every prime dividing `j-i < k <= x` divides `Q`. Hence the common divisor is `1`.

The exceptional-prime exclusion in the source proof also simplifies here. The product of pairwise shift differences is `Q^(k(k-1)/2) product_{1<=h<k} h^(k-h)`, whose prime factors all divide `Q`. Hence no prime in the source's sieve interval `(x^6,y]` divides a shift difference.

The lemma supplies a prime factor of each term no greater than `y = exp(x/(log x)^5)`. Since `n_i >= Q+1` and `log Q = (1+o(1))x`, for large `k` we have `Q+1 > y`. Hence each supplied prime factor is proper and each term is composite. In fact each term has a designated factor greater than `x^6`. These factors are pairwise distinct by the pairwise coprimality just proved.

Finally,

    n_{k-1} <= 1 + Q(exp(x)+k)
              = exp((2B+o(1))k).

This gives pairwise coprime, `k`-rough, composite progressions of length `k` at height `exp(O(k))`, conditional on the cited lemma.

## Sparse prime-counting countermodel

Let `M` be the union of the actual primes with one progression chosen as above for every sufficiently large `k`. No computability assertion is needed: the least admissible `t` fixes each choice.

For each sufficiently large `k`, every added term is at least `Q = exp((B+o(1))k)`. Thus, for `X >= 3`, only `O(log X)` values of `k` can contribute any added term below `X`, and each contributes at most `k`. Consequently

    #(M intersect [1,X]) = pi(X) + O((log X)^2).

The same absolute error bound holds in every residue class, uniformly in its modulus and residue. In particular the prime number theorem in each fixed reduced residue class transfers to `M`. The chosen progressions show

    limsup_{X -> infinity} L_M(X)/log X >= 1/(2B) > 0.

Their terms also have no prime factor at most their progression length, are pairwise coprime, and have coprime first term and common difference. This model is not a counterexample to Erdős 200: it includes composite numbers.

As a separate corollary, choosing progressions only for lengths `k=2^j`
reduces the total number of inserted elements below `X` to `O(log X)` by
geometric summation, while retaining the positive limsup along that
subsequence. The same bound applies to every residue-class count and every
additive exponential sum by the triangle inequality. This strengthening
remains conditional on the same unreviewed source lemma.

The roughness is also expressible in terms of the size of each added number: since `log n_i <= (2+o(1))x`, its least prime factor is greater than `(1/2-o(1)) log n_i`. The actual primes satisfy the same eventual condition. Thus, for every fixed `epsilon>0`, every sufficiently large element of `M` has no prime factor at most `(1/2-epsilon) log n`.

## Proof audit checkpoint

The application above is a direct hypothesis check, not a certification of the anti-sieve lemma. A preliminary reconstruction of its proof checked the following internal mechanisms:

* The local factors have mean zero; distinct linear forms have the negative pair correlation stated in the preprint when the exceptional prime divisors of shift differences are removed.
* For the signed divisor coefficients, the full weighted sum cancels exactly; at an uncovered form the collapsed weight is the sum of nonnegative omitted terms.
* The product cutoff and pairwise-coprimality restrictions are controlled by a power-moment bound and a union bound, respectively; the stated constants permit the number of forms to be a sufficiently small fixed multiple of `x`.
* The finite-interval comparison uses an absolute sum of coefficients at most `D^(3/2)` and therefore costs at most `D^3/T`; with `D=exp(x/4)` and `T=floor(exp(x))`, this error is exponentially small.
* Grouping squarefree divisors by their largest prime and applying Cauchy–Schwarz to the weighted logarithmic first moment gives the source's normalization `B` bounded above and below by positive absolute constants, using Mertens estimates. A second such grouping gives the reciprocal-square-log bound. The Euler-product comparison for the small-power deformation is uniform up to exponent `2/log y`.

These checks do not replace a line-by-line review of all divisor-sum estimates and dependence on absolute constants. No independent blind referee has assessed this note or the source lemma in this run. A next test is to have a separate reader check the full proof of Lemmas 3.3, 3.7, 3.8 and 3.9 in the exact preprint version, including all uniformity and truncation estimates.
