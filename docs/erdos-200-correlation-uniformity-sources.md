# Short-box prime correlations: quantitative scope

**Status, 23 December 2026.** Source-hypothesis comparison only. Neither
source below implies Erdős 200. We did not audit either proof.

## Short-box linear forms

[Matomäki, Shao, Tao and Teräväinen, *Higher uniformity of arithmetic
functions in short intervals I*, Theorem 1.7](https://www.cambridge.org/core/journals/forum-of-mathematics-pi/article/higher-uniformity-of-arithmetic-functions-in-short-intervals-i-all-intervals/6DF08E2A3EFABB2DD0DA6CDA38649B18),
2023, treats affine-linear forms `psi_i: Z^d→Z`, `1≤i≤t`, with
homogeneous coefficient vectors bounded by `L`, constant terms bounded
by `LX`, and pairwise linearly independent homogeneous coefficient
vectors. For fixed `epsilon>0`,

    X^(5/8+epsilon) ≤ H ≤ X^(1-epsilon),

and a convex body `K⊂(X,X+H]^d`, it gives

    sum_{n in K∩Z^d} product_i Lambda(psi_i(n))
        = beta_infinity product_p beta_p + o_{t,d,L}(H^d).

The little-oh is at fixed complexity parameters; it is not a uniform
error as `t` and `L` grow.

Direct fixed-endpoint forms `M-jQm` have `d=1` and pairwise dependent
homogeneous parts, so the theorem does not apply for `t≥2`. If start
and difference are both variables, the coefficients `(1,j)` are
pairwise independent, but `t=k` and a coefficient bound requires
`L≥k-1`; the theorem supplies neither uniformity in those parameters
nor a pointwise estimate for one endpoint. Its count concerns an entire
box and its stated remainder is on the scale `o(H^d)`, not an absolute
error certified below one.

## A much narrower conjectural tuple asymptotic

In [Pratt, *The irrationality of an infinite series involving omega(n)
under a prime tuples conjecture*, Conjecture 1.2](https://www.sciencedirect.com/science/article/abs/pii/S0022314X25001209),
2025, the asserted asymptotic for prime values of admissible distinct
positive linear forms is explicitly *conjectural*. It requires
`a_i,b_i≤(log log x)^100` and `K≤100 log log log x`, uniformly in the
forms. In the endpoint formulation with a variable interval of length
`B=exp(eta k+o(k))`, the slopes contain
`Q=exp((1+o(1))k)`; a useful growing moment has order `K≈k/log k`.
Both parameters lie far outside the conjecture's range. Moreover, this
is not an unconditional correlation theorem.

For context, [the endpoint application check](erdos-200-uniform-sieve-endpoint.md)
records an actual growing-dimensional upper-sieve theorem whose
hypotheses can hold in a subrange. Its factorial loss leaves a bound
of size `exp(eta k+o(k))`, insufficient to exclude a single multiplier.
