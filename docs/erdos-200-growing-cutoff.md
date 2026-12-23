# Slowly growing sieve cutoff: density, scalar denominator, and colors

Let `C>1` be fixed, `N=floor(exp(Ck))`, `Q=product_{p<=k}p`, and `B=floor((N-2)/((k-1)Q))`. Take a sequence `J=J(k)->infinity` satisfying `J log k=o(k)`, and let `y=k^J=exp(o(k))`. This note is an unreviewed parameter calculation; it does not bound the signed nonzero-frequency sector or prove Erdős 200.

## Periodic density remains exceptionally small

For the fixed-row periodic density `c_m` in `docs/erdos-200-zero-mode.md`, uniformly for `1<=m<=B`,

    log c_m = -k log J + O_C(k/log k + log log k),
    log(sum_{m<=B} L_m c_m) = (2C-1-log J)k + o(k).

The fixed-`J` proof in that note extends as follows. Uniform Mertens subtraction gives `sum_{k<p<=y}1/p=log J+O(1/log k)`, with the error controlled by the lower endpoint. The contribution of `k<p<=2k` and the quadratic tail for `p>2k` are each `O(k/log k)` exactly as there. The correction for `p|m` is `O_C(k/log k)`, independently of `y`, since `log m=O_C(k)` and the contribution from primes just above `k` can be bounded by summing over all of them. The low-prime product contributes `O(log log k)`. Finally `sum L_m=exp((2C-1+o(1))k)`.

Thus the periodic mean decreases like `exp(-k log J)`; it remains a mean over a complete CRT period, not a bound on the actual triangle.

## A uniform scalar Selberg denominator bound

The following elementary calculation was developed by the literature agent.
Suppose `0<=g(p)<=k/p` for primes `p>k`, put `h(p)=g(p)/(1-g(p))`, and let

    G(R) = sum_{d<=R, d squarefree, p|d implies p>k} product_{p|d} h(p).

The sum may be restricted to any desired finite set of primes, for example `p<=y`. For every fixed `A>0`, uniformly in the admissible local densities and all `R<=exp(A k log J)`,

    log G(R) = O_A(k).

Proof. With `sigma=1/log k`, the inequality `1_{d<=R} <= (R/d)^sigma` and `h(p)<=k/(p-k)` give

    G(R) <= R^sigma product_{p>k} (1 + [k/(p-k)] p^(-sigma)).

The negative power is essential. The logarithm of the product over `k<p<=2k` is `o(k)`: for `p-k<=k/(log k)^2`, use at most that many integers and a per-term bound `log(2k)`; for the other primes use `pi(2k)=O(k/log k)` and a per-term bound `O(log log k)`. For `p>2k`,

    sum log(1+[k/(p-k)]p^(-sigma))
       <= 2k sum_{p>2k} p^(-1-sigma) = O(k).

For the final inequality, Chebyshev's prime bound and partial summation reduce the sum to a constant multiple of `integral_{2k}^infinity dt/[t^(1+sigma) log t]`, plus a bounded endpoint term. The integral is `E_1(sigma log(2k))=O(1)`. Finally `sigma log R <= A k log J/log k <= A k` for large `k`, since `J log k=o(k)`.

In contrast, the reciprocal of the full local survival product over `k<p<=y` is `exp(k log J+O(k/log k))`. Thus the scalar optimized-square denominator at all these levels misses that full density by an exponential factor whose logarithm grows faster than `k`. This is a statement about this scalar Selberg denominator, not about every joint, multidimensional, or signed weight.

In particular, the level `R=N^t=exp((Ct+o(1))k)` used when a sector contains `t=O(log J)` distinct colors satisfies the bound. If `log J=o(log k)`, a further optimization `sigma=A(k)/log k`, with `A(k)->infinity` slowly and `A(k) log J/log k->0`, yields `log G(R)=o(k)` at such levels. The proof uses the same split; the large-prime integral tends to zero and the near-`k` contribution stays `o(k)`.

## A conditional diagonalization of bounded colors

Assume [the separately derived bounded-color assertion](erdos-200-bounded-colors.md): for each fixed `t`, fixed `J`, and fixed `C` with `log J>(t+1)C-1`, the full grouped contribution from at most `t` colors is `o(1)` as `k->infinity`. The fixed-parameter assertion passed two blind reviews; the diagonal extension in this note has not received a separate blind review.

One may choose a very slowly increasing step function `t(k)->infinity` and a step function `J(k)->infinity` with `J(k)log k=o(k)` such that that grouped contribution is still `o(1)`. Indeed, for each integer `s>=1`, choose a fixed `J_s` with `log J_s>(s+1)C-1`. The assumed assertion provides a threshold `K_s` beyond which the absolute grouped contribution is below `1/s`. Increase the thresholds so they are strictly increasing and `J_s log k/k < 1/s` for every `k>=K_s`. For `K_s<=k<K_(s+1)`, set `t(k)=s`, `J(k)=J_s`. Then `J(k)log k/k->0` and the controlled grouped contribution tends to zero.

This diagonal argument makes the number of controlled colors grow, but gives no rate and leaves all sectors with more than `t(k)` colors. It cannot establish the missing signed estimate. Simply letting `t` grow in any fixed-parameter theorem is not justified; this argument instead chooses the growth after all fixed-stage thresholds have been specified.

## Remaining research test

To extend beyond the scalar denominator, a candidate method must either preserve cancellation among color assignments or exploit the special two-dimensional origin correlations at high primes. The known binary-form divisor bounds discussed in [the literature note](erdos-200-literature-2026.md) allow constants depending on total degree and use nonnegative weights; increasing `y` does not improve those quantifiers. A concrete next test is to bound the signed sum of assignments with more than `t(k)` colors uniformly at the distinguished triangle endpoints, with losses small compared with the growing `k log J` density exponent. No such bound is supplied here.
