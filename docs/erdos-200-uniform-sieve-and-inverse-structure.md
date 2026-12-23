# Two uniform sieve inputs and their endpoint limits

**Status, 23 December 2026.** Source-checked application comparison; no
new bound for Erdős 200 and no novelty claim.

## Growing linear-form dimension

Ford, Konyagin and Luca, [Lemma 5.1](https://ford126.web.illinois.edu/wwwpapers/chains.pdf),
give an absolute `delta>0` and a uniform upper bound for the count of
`n≤x` where `s` primitive integer linear forms `a_i n+b_i` are prime
and greater than `s`. If `x≥10`,

    s ≤ delta log x/log log x,
    D := sum_p (s-xi(p)) log p/p ≤ delta log x,

where `xi(p)` is the number of roots of the product of the forms modulo
`p`, then the count is

    ≪ x * (2^s s!/(log x)^s) * S
        * exp(O((sD+s² log log x)/log x)),                 (1)

with `S=product_p (1-xi(p)/p)(1-1/p)^(-s)`. An independent published
transcription explicitly including the factor `x` is [here](https://cs.uwaterloo.ca/journals/JIS/VOL24/Booker/book7.pdf).

In the `B=1` primorial case, take `Q=product_{p≤k}p`, `x=Q`, and
the forms `n+jQ` for `s` distinct `j` in `{0,...,k-1}`. Then
`xi(p)=1` for `p≤k` and `xi(p)=s` for `p>k`, so

    D = (s-1) sum_{p≤k} log p/p = (s-1)(log k+O(1)).

If `s≈a k/log k`, the dimension and `D` hypotheses both constrain `a`
by the theorem's unspecified constant `delta`. Moreover, even if one
formally evaluates the displayed majorant in this range, its factorial
cost is `log(s!)=a k+o(k)`, cancelling the `-a k+o(k)` supplied by the
denominator `(log x)^s`. The singular series satisfies
`log S=o(k)` in this setting and the exponential error factor is
nonnegative. The resulting upper bound remains `exp(k+o(k))`, far
above 1. Thus (1) does not yield the growing factorial-moment target or
pointwise exclusion. This comparison evaluates the bound only where its
stated hypotheses hold; it does not extrapolate them.

## Additive structure in an inverse sieve

Croot, Mao and Yip, [Theorem 1.1, arXiv:2510.08862v2](https://arxiv.org/html/2510.08862),
show the following. For `0<epsilon<1/2`, `N>N_0(epsilon)`,
`(4C log N)^(1/(2epsilon))≤y≤N`, and at least
`C y^(1-2epsilon) log N/log y` primes in `[y,2y]`, suppose each
prescribed **allowed** set `R_p` is an arithmetic progression in
`Z/pZ` of size at most `p^(1/2-epsilon)+1`. Then the set of integers
in `[0,N]` lying in every `R_p` is itself an arithmetic progression,
of length at most `(2y)^(1/2-epsilon)+1`.

For the fixed-endpoint sieve, the forbidden set is a scaled inverse
interval. For `p>k`, the allowed set has `p-k+1` elements, and hence
is much too large for this theorem when `p≫k`; it is not known to be
a short progression either. Also, the singleton `B=1` interval is
outside the theorem's `y≤N` regime. Even a conclusion that a survivor
set is an arithmetic progression would require extra information to
exclude a singleton. These are hypothesis and conclusion barriers, not
a general impossibility statement about inverse-sieve methods.
