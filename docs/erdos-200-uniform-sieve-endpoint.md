# Endpoint application of the Ford–Konyagin–Luca sieve

**Status.** Non-blind technical check, 23 December 2026. This does not
prove Erdős 200. See the [source comparison](erdos-200-uniform-sieve-and-inverse-structure.md)
for the lemma's statement.

Let `Q=product_{p≤k}p`, let `M` be a prime endpoint, and define `B` as
in the endpoint reduction with `1/2<theta<1`. Assume

    log B=eta k+o(k), eta>0,  r=ceil(a k/log k), a>0,

and select any `r` distinct indices `j` in `{1,...,k-1}`. Set
`n=B+1-m` for `1≤m≤B`. Then `1≤n≤B` and

    M-jQm = jQ n + (M-jQ(B+1)) =: L_j(n).

This shift includes `m=B` in the positive-integer count; `n=B-m`
instead starts at `n=0`, which would require separate inclusion.

The endpoint definition implies `M>k`, and all forms exceed
`M^theta>r` for large `k`. Since `M` is prime and `M∤jQ`, each form
is primitive: `gcd(jQ,M-jQ(B+1))=1`. The [original Lemma 5.1](https://www.ford126.web.illinois.edu/wwwpapers/chains.pdf)
requires positive coefficients and integer intercepts; it imposes no
sign or separate size bound on the intercepts. The negative intercepts
here are therefore allowed. Also `M^theta>sqrt(B)` because `B<M` and
`theta>1/2`, so a prime value cannot itself be a sieving prime up to
`sqrt(B)` in this application.

If `xi(p)` counts roots of the product of the selected forms modulo
`p`, then exactly

    xi(p)=0  if p≤k,
    xi(p)=1  if p=M,
    xi(p)=r  if p>k and p≠M.

For the last case, the roots are distinct because the selected indices
are distinct, less than `k`, and nonzero modulo `p`. For `p≤k`, slopes
vanish and all constants are nonzero modulo `p`.

The lemma's statistic is thus

    D = r sum_{p≤k} log p/p + (r-1) log M/M = (a+o(1))k.

If `delta>0` is the absolute constant in the lemma, its dimension and
`D` hypotheses both hold for fixed `a<delta eta`, because
`log B/log log B=(eta+o(1))k/log k`. Also `B≥10` eventually.

The singular series is

    S=(Q/phi(Q))^r (1-1/M)^(1-r)
      product_{p>k, p≠M} (1-r/p)(1-1/p)^(-r).

Since `r/k→0`, Taylor expansion gives
`log S=r log(Q/phi(Q))+O(r²/k+r/M)=o(k)`. The lemma's exponential
error exponent is `(rD+r² log log B)/log B=o(k)`. Finally,
`log(r!)-r log log B=o(k)` and `r log 2=o(k)`, so the logarithm of
the numerical upper-bound expression is `eta k+o(k)`. It remains
exponentially larger than 1 and does not exclude one multiplier.

The extracted primary-source text can omit the factor `x` from the
displayed bound; its proof uses `x/G(sqrt(x))`, and the published
[Booker transcription](https://cs.uwaterloo.ca/journals/JIS/VOL24/Booker/book7.pdf)
includes `x`. This is an application check, not a full proof audit.
