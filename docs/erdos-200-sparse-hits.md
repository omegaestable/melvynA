# Rare starts in the fixed-step sieve

**Erdős 200 remains unsolved here.** For integers \(N\ge2\), let \(L(N)\) be
the maximum \(k\) such that integers \(a\ge2,d\ge1\) give \(k\) primes
\(a,a+d,\dots,a+(k-1)d\le N\). Is \(L(N)=o(\log N)\) as \(N\to\infty\)?
All logarithms are natural. If \(a<k\), term \(a\) (indexed from zero) is
composite. Thus \(a\ge k\). Every prime below \(k\) divides \(d\), since
otherwise the first \(p\) terms include a multiple of \(p\) larger than
\(p\). The prime number theorem (PNT) gives \(L(N)\le(1+o(1))\log N\).

The following estimate concerns **which terms can be removed with absolute
values** in a signed expansion. Sol proposed the pointwise product budget in
the December 27 supervision. The host adds an exponential bound on the number
of starts near that budget, improving both cutoffs. No novelty is asserted.

## Claim

Fix \(C>1\) and \(s>0\). Let \(k\) tend to infinity through integers. Put
\[
 H=\lfloor e^{Ck}\rfloor,\quad z=\sqrt H,\quad L=\log k,\quad
 \lambda=\log L,\quad W=kL,\quad Q=\prod_{p\le k}p .
\]
Take any \(d>0\) divisible by \(Q\) with \((k-1)d\le H/2\), and set
\(J=(z,H-(k-1)d]\cap\mathbb Z\). For primes \(p\le z\), let \(I_p(n)\)
indicate that \(p\) divides some \(n+jd\), \(0\le j<k\). Define
\[
 v_p=\begin{cases}1/p&p\mid d,\\ k/p&p\nmid d,\end{cases}
 \quad g_p(n)=\frac{v_p-I_p(n)}{1-v_p},\quad
 \delta=\prod_{p\le z}(1-v_p),\qquad
 U_D=H^{-1}\sum_{n\in J}\prod_{p\mid D}g_p(n).
\]
Here \(D\) ranges over squarefree products of primes through \(z\), including
1, and \(\omega(D)\) counts its prime factors. Set
\[
 a_*=\min(1,C/2),\qquad
 B=2W+(\log C-C-2-2\log 2-2s)k,\qquad
 r=\left\lfloor k-\big(C+1+\log(2a_*/C)-a_*+s\big)k/L\right\rfloor .
\]
Uniformly in the allowed steps, for all sufficiently large \(k\),
\[
 \boxed{H\delta\sum_{\log D\le B\ \text{or}\ \omega(D)\le r}|U_D|
 \le e^{-sk/2}.} \tag{1}
\]
Relative to using only the worst start, this raises \(B\) by \(Ck\)
and raises \(r\) by \((a_*-\log(2a_*/C))k/L+O(1)\).

## Proof

We use PNT and Mertens' reciprocal prime sum. Uniformly in \(d\),
\[
 \log(H\delta)=-W+k\lambda+(C-\log(C/2)+o(1))k. \tag{2}
\]
Indeed primes through \(k\) cost \(O(\lambda)\) in \(-\log\delta\).
For the \(m=O(k/L)\) primes in \((k,2k]\) their distinct positive
distances from \(k\) bound the cost by \(\log((2k)^m/m!)=o(k)\).
Above \(2k\) the quadratic error is \(O(k^2\sum_{p>2k}p^{-2})=O(k/L)\)
by dyadic summation. At most \(O_C(k/L)\) extra divisors of \(d\) there
change bounded terms. The main contribution is \(k\sum_{2k<p\le z}1/p
=k(L-\lambda+\log(C/2)+o(1))\).

Write \(S(n)=\{p\le z:I_p(n)=1\}\), \(h(n)=|S(n)|\), and \(T=Ck^2\).
The distinct hit primes divide the product of the \(k\) terms, so
\(\sum_{p\in S(n)}\log p\le T\). In particular
\(h(n)\le(C/2+o(1))k^2/L\), since \(h(n)!\le e^T\).
At a hit \(|g_p|=1\), and at a miss it is \(\beta_p=v_p/(1-v_p)\).
We have \(\sum_{p\le z}\beta_p=O_C(kL)\), by summing \(k/(p-k)\) up
to \(2k\) above \(k\), \(2k/p\) thereafter and \(1/(p-1)\) below.
For \(t=1/2+O_C(\lambda/L)\) the weighted sum
\(\sum_p\beta_p p^{-t}=o(k)\), by multiplying the part above \(k\) by
\(k^{-t}\) and bounding the rest directly.

### Counting starts with many hits

For any \(2\le Y\le z\) put \(m=\lfloor\log H/\log Y\rfloor\).
If \(A\) is a set of \(m\) primes through \(Y\), then
\(\prod_{p\in A}p\le H\). Each prime has \(pv_p\) hit residues, since
for \(p\nmid d\) we have \(p>k\). The Chinese remainder theorem (CRT)
and the length bound on \(J\) give at most \(2H\prod_{p\in A}v_p\)
simultaneous hits. Thus for an integer \(M\ge m\),
\[
 H^{-1}\#\{n\in J:|S(n)\cap[2,Y]|\ge M\}
 \le \frac{2(\sum_{p\le Y}v_p)^m}{m!\binom M m}
 \le 2\left(\frac{\sum_{p\le Y}v_p}{M-m+1}\right)^m . \tag{3}
\]
This counts subsets of distinct hits. For \(Y=k^{u+o(1)}\) with fixed
\(u>1\), \(\sum_{p\le Y}v_p=O_u(k)\). Whenever \(M=k^{2+o(1)}\)
the right side is at most \(\exp((-C/u+o(1))k)\).

For every fixed \(0<a\le C/2\), if \(h(n)\ge ak^2/L\), at least
\((a-C/u)k^2/L\) hits lie below \(k^u\) for any fixed \(u>C/a\), by
the product budget. Taking a limsup of the normalized logarithm in
(3), then letting \(u\downarrow C/a\), gives
\[
 H^{-1}\#\{n\in J:h(n)\ge ak^2/L\}\le e^{(-a+o(1))k}. \tag{4}
\]

### Discarding small supports

At each start the sum of the absolute products for \(\omega(D)\le r\)
is at most \(\sum_{j=0}^r(h(n)+O_C(kL))^j/j!\), by expanding powers.
When \(h(n)\le b k^2/L\) for fixed \(b>0\), its logarithm is at most
\[
 W-k\lambda+(1+\log b-q+o(1))k,\qquad
 q=C+1+\log(2a_*/C)-a_*+s .
\]
Indeed use the upper envelope \(M'=b k^2/L+O_C(kL)>r\) and
\((r+1)(eM'/r)^r\). To average over \(J\) with denominator \(H\),
partition \(h(n)L/k^2\) into intervals \([a,b]\) of fixed mesh
\(\epsilon\), through \(C/2+\epsilon\). On each interval use (4) at
its left endpoint (the trivial bound for \(a=0\), and omit any fixed
\(a>C/2\) eventually). Since \(\log b-a\le\log b-b+\epsilon\), taking
the limsup and then \(\epsilon\downarrow0\) replaces \(\log b\) above
by \(\max_{0<x\le C/2}(\log x-x)=\log a_*-a_*\). Multiplication by
\(H\delta\) in (2) now gives at most \(e^{(-s+o(1))k}\).

### Discarding small products

For any \(t>0\) and each start the sum of absolute products for
\(\log D\le B\) is at most
\[
 \exp\left(tB+\sum_{p\in S(n)}p^{-t}+\sum_{p\le z}\beta_p p^{-t}\right).
 \tag{5}
\]
Take \(t=1/2-(\lambda-\tfrac12\log C)/(2L)\).
Since \(p^{-t}/\log p\) decreases, the product budget gives
\[
 \sum_{p\in S(n)}p^{-t}
 \le \sum_{p\le T}p^{-t}+(T-\vartheta(T))T^{-t}/\log T
 =(1+o(1))k,
\]
where \(\vartheta(T)=\sum_{p\le T}\log p\). For the inequality compare
omitted primes below \(T\) and added ones above it at the same ratio.
For the asymptotic, PNT and partial summation give
\(\sum_{p\le x}p^{-t}\sim x^{1-t}/((1-t)\log x)\) uniformly for
\(t\in[1/3,2/3]\) (split at \(\sqrt x\) and integrate the PNT estimate).
Here \(T^{1-t}\sim kL\) and \(\vartheta(T)\sim T\).

Take \(Y=k^2 L^8\) and \(M=\lceil k^2/L^6\rceil\). By (3) the fraction
of starts with at least \(M\) hits through \(Y\), using denominator \(H\),
is at most \(e^{(-C/2+o(1))k}\). Their contribution to the average in
(5) is at most \(\exp(tB+(1-C/2+o(1))k)\).

On the other starts use \(t'=t-C/L>0\) in (5). The first \(M\) primes
lie below \(k^2/L^4\) by PNT, so hits through \(Y\) contribute at most
\(\sum_{p\le k^2/L^4}p^{-t'}=o(k)\) by the same partial summation.
Larger hits cost at most \(T Y^{-t'}/\log Y=o(k)\). As
\(t'B=tB-(2C+o(1))k\), these starts satisfy the preceding average bound
as well. Substitution of \(B,t\) and (2) gives \(e^{(-s+o(1))k}\)
after normalization. The triangle inequality for the interval averages
and addition of the two bounds prove (1).

## What remains

Writing \(A_d\) for the number of all-prime starts in \(J\), expansion of
\(\prod_{p\le z}(1+g_p)=\delta^{-1}\prod_{p\le z}(1-I_p)\) gives
\[
 \left|A_d-H\delta\sum_{\log D>B,\ \omega(D)>r}U_D\right|\le e^{-sk/2}.
\]
The cutoff includes equality at \(\sqrt H\), and every term exceeds it.
Thus an upper bound \(1/2\) for the remaining **signed** quantity would
exclude every survivor by integrality. Conversely, if \(A_d=0\), that
bound holds eventually. No such signed estimate is proved here.

For the transfer, failure of little-o gives progressions of lengths
\(m\to\infty\) ending at \(P\le e^{O(m)}\). Keep the last \(k=\lfloor
m/2\rfloor\) terms, all above \(P/2\), with \(Q\mid d\). Pass to a
subsequence with \(\log P/k\to c\ge2\) by the elementary bound, and fix
\(c<C<2c\). Eventually \(P<H/2\) and \(P/2>\sqrt H\), so a survivor occurs
in our range. Conversely unbounded survivors for one \(C\) give
\(\limsup L(H)/\log H\ge1/C\). An estimate averaged over the steps
would still need to handle the exceptional steps.
