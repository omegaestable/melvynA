# A polynomial test on screened starts

**Unsolved.** A single positive zero-hit count already defeats the desired polynomial. A discrete least-squares argument shows the other bins add at most an explicit exponentially small multiple of their maximum. We have no adequate estimate for those actual bins for all large $k$. The [root question](erdos-200-target.md) and its established logarithmic bound are unchanged.

## Exact scope

Use the [frozen question](../examples/erdos200/screened-starts.md) and [obstruction](../examples/erdos200/screened-starts.json). Fix $H=\lfloor e^{3k}\rfloor$, $Q=\prod_{p\le k}p$, $m=\lfloor k/2\rfloor$. For integers $\sqrt H<n\le H-(k-1)Q$, retain $n$ if all $n+iQ$, $0\le i<k$, avoid prime divisors at most $H^{1/3}$. Let $b_j$ count retained starts with exactly $j$ distinct prime divisors of the product in $(H^{1/3},\sqrt H]$. Each term has at most two factors with multiplicity. A prime in the band cannot hit two terms for large $k$, since it divides neither $Q$ nor a nonzero index difference. In particular $0\le j\le 2k$. The zero bin counts exactly the progressions of primes on this slice.

Write $\lambda=\min\sum b_jP(j)^2$ over real $P$ of degree at most $m$ with $P(0)=1$. The question asks if $\lambda\le1/2$ eventually. A positive answer would exclude these progressions for this step and height. Failure need not produce any prime progression. The test is stronger than the zero-bin assertion alone.

## Controlling the positive bins

Put $M=2k$, $B=\max_{1\le j\le M} b_j$ and
\[
 \rho=\prod_{r=0}^{m}\frac{M-r}{M+r+1}.
\]
The [standalone grid argument](../examples/erdos200/grid-proof.md) proves
\[
 b_0\le \lambda\le b_0+B\,\rho/(1-\rho).
\]
It uses a determinant ratio for polynomial fitting on consecutive nodes. The related uniform discrete orthogonal polynomials are the zero-parameter Hahn family, covered by [NIST DLMF `18.19](https://dlmf.nist.gov/18.19). The proof here derives the ratio directly.

The exponential rate of the multiplier is $-c_*$ with
\[
 c_*=\tfrac32\log\tfrac32+\tfrac52\log\tfrac52-4\log 2
      =0.1263357696\ldots .
\]
Thus if $B\le \exp((c_*-\epsilon)k)$ eventually for some fixed $\epsilon>0$, then $\lambda=b_0+o(1)$. In that regime the polynomial test is eventually equivalent to the vanishing of the zero bin. This condition on $B$ alone cannot exclude $b_0>0$.

**Correction to the continuous estimate.** Kimi's proposed Chebyshev proof applied the squared decay exponent to the unsquared polynomial. Map $[1,2k]$ linearly to $[-1,1]$ and normalize $T_m$ to equal one at zero. Its supremum is
\[
 1/\cosh\!\left(m\operatorname{arcosh}\frac{2k+1}{2k-1}\right)
 =\exp\!\left(-\sqrt{k/2}+O(1)\right).
\]
Indeed $\operatorname{arcosh}(1+t)\sim\sqrt{2t}$, with relative error $O(t)$. Squaring gives the exponent $-\sqrt{2k}+O(1)$. The proposed sufficient condition $b_0=0$ and $\sum_{j>0}b_j\le\frac12 e^{\alpha\sqrt{k}}$ with fixed $\alpha<\sqrt2$ survives. The discrete calculation above permits a much larger positive-bin envelope.

## Exact finite checks

Both independent Inkling attempts and Kimi reduced the problem to a Gram matrix of actual counts. If there are at most $m$ occupied positive bins, put roots at their indices to get $\lambda=b_0$. Otherwise write $v(j)=(1,j,\ldots,j^m)^T$, $G=\sum_{j>0} b_j v(j)v(j)^T$. The positive support gives full rank, and Cauchy–Schwarz in this inner product yields $\lambda=b_0+1/(v(0)^TG^{-1}v(0))$.

Run `python examples/erdos200/screened_starts.py`. The script sieves the actual interval and solves the weighted normal equations over the rationals. Independent trial division checks every bin for $k=2,3$. The [tests](../tests/test_screened_starts.py) also compare the grid formula to exact least squares for all $0\le d<M\le13$.

| $k$ | $b_0$ | $\lambda$ |
| ---: | ---: | ---: |
| 2 | 17 | $269/15$ |
| 3 | 100 | $4504/35$ |
| 4 | 93 | $128200064/1054417$ |
| 5 | 560 | $509767514767/614432177$ |

All four finite cases fail already at the zero bin. No conclusion about eventual behavior follows. The [interpolation obstruction](erdos-200-three-hour-audit.md) remains a separate way to disprove a certificate with many occupied positive bins.

DeepSeek and GLM 5.4 independently passed the standalone grid argument in `bab82658b1bd4ca2`. The [live consultation](validation.md) ended before an Astra response was recorded. The next arithmetic test is to bound the maximum occupied positive bin at the displayed exponential scale. This leaves the zero bin separate.
