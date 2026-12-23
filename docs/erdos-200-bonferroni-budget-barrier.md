# A barrier for the absolute-error Bonferroni proof

**Status.** New elementary diagnostic by the structural agent, 23
December 2026. It has not had independent blind review. It concerns the
specific positive CRT error budget in the relative-sieve proof; it is
not a lower bound for actual CRT errors and does not rule out an
argument exploiting cancellation or the inverse-residue structure.

Let `k` grow, let `1<=t<=k-1`, and let

    P={p prime:k<p<=k^2},   N=|P|,   w_p=t/p,
    mu=sum_{p in P} w_p,   V=product_{p in P}(1-w_p).

The prime number theorem and Mertens' theorem give

    N=(1/2+o(1)) k^2/log k,       mu=(log 2+o(1))t.           (1)

Let `e_s` be the `s`th elementary symmetric sum of the `w_p`, with
`e_0=1`. The degree-`r` even Bonferroni upper bound for the
complete-period avoiding density is

    U_r=sum_{s=0}^r (-1)^s e_s.                               (2)

For the endpoint sieve with `t` selected positions, the absolute
CRT class-counting error budget through degree `r` is

    S_r=sum_{s=0}^r binom(N,s)t^s.                            (3)

The following estimates explain why this particular upper-bound
calculation cannot produce an absolute survivor bound in an interval of
length `B=exp(Theta(k))`.

## A useful truncation needs order proportional to `t`

Uniformly for all `1<=s<=floor(t/4)`,

    e_s/e_(s-1) >= [mu-(s-1) max_p w_p]/s > 1               (4)

for all sufficiently large `k`. The inequality follows by writing
`s e_s=sum_p w_p e_(s-1)^(p)`, where the superscript omits `p`, and
bounding the repeated-weight contribution by
`(s-1)(max_p w_p)e_(s-1)`. Since `max_p w_p<1` and
`mu>0.68t`, the numerator in (4) is greater than `0.43t`, whereas
`s<=t/4`.

Consequently, for any even `r<=floor(t/4)`,

    U_r=1+sum_{j=1}^{r/2}(e_(2j)-e_(2j-1)) >= 1.          (5)

Thus no such truncation even improves the trivial full-period
proportion bound. This includes `r=0`; for very small `t` the indicated
range may contain no other even order.

## The corresponding error budget is too large

Suppose `t>=8` and `r>t/4`. Set `s=floor(t/4)`. Since `s<=r`,
`s<=t/4`, and `s<N`, the usual binomial lower bound gives

    S_r >= binom(N,s)t^s >= (Nt/s)^s >= (4N)^s
        = exp(Omega(t log k)).                                (6)

The implicit constant is absolute and the lower bound is on the
**budget** in (3), not on the true error. Thus if one insists that
this budget be at most `B<=exp(Ck)` for fixed `C`, (6) forces
`t=O_C(k/log k)`. For bounded `t` the same conclusion is immediate.
In that range `max w_p=o(1)`, and (1) yields uniformly

    log V=-(log 2+o(1))t.                                    (7)

If in addition `B>=exp(eta k)` for fixed `eta>0`, then

    B V >= exp(eta k-O_C(k/log k)),                           (8)

which diverges exponentially. The complete-period main term is already
much larger than one in the range where the displayed triangle budget
is bounded by the interval length. More precisely, even Bonferroni
gives `U_r>=V`, so the actual positive upper-bound expression
`B U_r+S_r` is at least `BV`.

Conversely, obtaining `BV<=1` with `B>=exp(eta k)` forces
`t=Omega_eta(k)`: if `t=o(k)`, (7) gives `log V=o(k)` and hence
`BV=exp(eta k-o(k))`. A useful even truncation then needs `r>t/4`, and
its positive CRT budget is `exp(Omega_eta(k log k))`, larger than
`B<=exp(Ck)` by an exponential factor on the `k log k` scale.

These statements do not establish that the **actual** incomplete-CRT
errors are large. To get an absolute estimate one could try, for
example, to exploit cancellation between them or special arithmetic of
the forbidden classes `M(jQ)^(-1) mod p`. Nothing above rules that out.
The result also does not address different sieve weights or different
prime bands.
