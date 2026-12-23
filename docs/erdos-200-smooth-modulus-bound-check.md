# Smooth-modulus bounds at the primorial scale

**Status, 23 December 2026.** Source and parameter checks, not a proof
audit and not a solution of Erdős 200. Put `Q=product_{p≤k}p`. In the
`B=1` endpoint case `M=Theta(kQ)`, hence `log M/log Q→1`.

## Xi–Zheng

[Xi–Zheng, Theorem 1.3](https://arxiv.org/html/2404.01003) states that
for squarefree, sufficiently smooth `q∼x^varpi` and fixed
`varpi∈[3/10,3/4]`, one may take `C(varpi)=24/(15-16varpi)` in

    max_{(a,q)=1} pi(x;q,a) ≤ (C(varpi)+epsilon)x/(phi(q)log x).

The primorial satisfies the smoothness and squarefree hypotheses, but
the `B=1` exponent `log Q/log M→1` is outside that range. For fixed
eligible `varpi<1`, the bound at `q=Q` is exponentially larger than
`k`, so it does not rule out a `k`-term progression.

## Cochrane–Granville–Zheng

[Cochrane–Granville–Zheng, arXiv:2601.10927v1, Corollary 4](https://arxiv.org/html/2601.10927),
an unreviewed January 2026 preprint, states a bound for fixed
`L∈[20/9,8]` under `q∈N(q^delta)` and `(q,M_delta)=1`, with delta
sufficiently small and fixed. Its stated constants are

    C_L = 5L/(5L-6)  for 20/9≤L≤12/5,
          2           for 12/5≤L≤8.

The displayed bound uses `x` without defining it there; interpreting
`x=q^L` gives the evident normalization. The source does not assert
that its fixed exceptional integer `M_delta` is greater than 1.

For fixed delta, remove that coprimality obstacle by setting
`R=product_{p|M_delta}p` and `q=Q/R` once all primes dividing `R`
are at most `k`. Every `Q`-step progression lies in a class modulo
`q`, `(q,M_delta)=1`, and `q` remains squarefree and smooth. However,
`log M/log q→1`, still outside `L≥20/9`. The standard short-interval
Brun–Titchmarsh bound on the interval of length `(k-1)Q` gives

    number of primes in the q-class
      ≤ (2e^gamma phi(R)+o(1))k,

because `phi(q)=phi(Q)/phi(R)` and `Q/phi(Q)~e^gamma log k`. This
exceeds `k` and therefore does not exclude a full progression.

Corollary 2 of the same preprint requires fixed positive delta and
epsilon and an interval of length `T≥y^(1+epsilon)`, where
`y=q^delta` and `q∈N(y)`. This class permits at most one prime factor
in `(y,y²]` and otherwise requires prime-power divisors at most `y`.
For fixed `R`, the two largest primes of `q=Q/R` are both `(1+o(1))k`,
so `y` is at least the second largest and `T≥k^(1+epsilon+o(1))`.
The desired length `T=Theta(k)` is outside the stated range. The
authors also say their proof requires `delta≫1/log log q`, which makes
`y` vastly larger than `k` here. Taking delta or epsilon to zero would
require uniformity in their constants and, for varying delta, control
of the changing exceptional integer; this is not supplied by the
fixed-parameter corollary.

## Actual count at one difference

The session's earlier check of Elsholtz's theorem gives a genuine
uniform upper bound for the number of starts at each single step `d`
when `k≥c log N`: at most

    2N exp(-(1/4+o(1))log N log_3 N/log_2 N).

Use its `k-1` positive offsets `d,...,(k-1)d`, dropping the first-prime
condition. The bound is `N^(1-o(1))`, not below one.
