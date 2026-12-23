# A uniform median for a growing-dimensional sieve

**Status.** This note answers a technical question posed in the explanation
of the earlier Professor consultation `d754751320474e40`; it does not
resolve Erdős Problem 200. The calculation was derived by the host in this
session. The clarified candidate, SHA-256
`9f220efb639ce7abe3dcab4b639b3319869857a133aaa6d9657ec0f4efdf6c05`,
passed two fresh blind natural-language reviews in audit
`55778fd1f3ec4a08`. An earlier candidate remains disputed in audit
`6dbd108a3b9e40a9`: one reader's cosmetic comment was parsed as uncertain;
the sum over all integers in that version was an intentional upper bound.
Neither audit is formal or human verification. The argument uses the usual
Mertens estimate `sum_{p<=x} log(p)/p = log x + O(1)`. No novelty is claimed.

For an integer `k >= 2` and real `z >= k^2`, put

    beta_p = (k(p-1)+1)/p^2,    g(p) = beta_p/(1-beta_p),
    F(k,z) = product_{k<p<=z} (1+g(p)),
    S_L(k,z) = sum_{n<=exp(L), n | product_{k<p<=z} p} product_{p|n} g(p),
    L_half(k,z) = inf {L : S_L(k,z) >= F(k,z)/2}.

Products and sums are over primes where indicated. Then, uniformly over
all `z >= k^2`,

    L_half(k,z) = k log(z/k) [1 + O(1/log k) + O(1/sqrt(k))].

In particular `L_half(k,z)/(k log(z/k)) -> 1` as `k -> infinity`, uniformly
in that range. This supplies the positive upper and lower constants asked
for in the earlier handoff for sufficiently large `k`.

## Proof

For `p>k`, `0<beta_p<1`. Normalize the weights in `F` to define a random
squarefree divisor `n`: the events `p|n` are independent and have
probabilities `g(p)/(1+g(p)) = beta_p`. For `Y = log n`,

    E Y = sum beta_p log p,
    Var Y = sum beta_p (1-beta_p)(log p)^2.

The normalized partial sum `S_L/F` is exactly `Pr(Y <= L)`, so `L_half`
is a lower median of `Y`. Write `H=log(z/k)`. Since
`beta_p=k/p-(k-1)/p^2`, Mertens' estimate gives, uniformly for `z>=k^2`,

    E Y = k H + O(k) + O(log k).

Indeed the correction is bounded by
`k sum_{n>k} log n/n^2 = O(log k)`. In particular `E Y = kH(1+O(1/log k))`
uniformly, because `H>=log k`.

Moreover, since `log p <= log z`,

    Var Y <= (log z) E Y <= 2 H E Y,

where the final inequality follows from `z>=k^2`. Thus
`sqrt(Var Y)/(E Y)=O(k^(-1/2))` uniformly. Chebyshev's inequality with
radius `2 sqrt(Var Y)` puts probability at least `3/4` inside the interval
around the mean. Therefore every lower median lies within that radius of
the mean. Combining the estimates proves the displayed formula. ∎

## What remains open

The formula says the usual divisor-sum Euler product reaches half its
mass only at a level with logarithm about `k log(z/k)`. It does not prove
that all possible sieve weights require that level, bound the signed
finite-interval remainder, or rule out a single prime progression. Those
are separate obligations.
