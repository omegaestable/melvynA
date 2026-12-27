# What grouping can prove in the fixed-step sieve

**The original question remains open here.** For integers \(N\ge2\), let \(L(N)\)
be the maximum \(k\) for which integers \(a\ge2,d\ge1\) give \(k\) primes
\(a,a+d,\ldots,a+(k-1)d\le N\). Is \(L(N)=o(\log N)\) as \(N\to\infty\)?
All logarithms are natural. The [elementary bound](erdos-200-target.md)
remains \(L(N)\le(1+o(1))\log N\).

**Scoped claim.** In the [fixed-step expansion](erdos-200-signed.md), suppose
we sum with signs over a set of primes \(A\), then take absolute values
separately for each support outside \(A\). At the proposed high-product
threshold this succeeds exactly when \(A\) alone already hits every start.
This applies to the exact product on starts. The polynomial filter at a fixed
endpoint has different coefficients.

## Statement

Fix \(C>1\), let \(k\to\infty\) through integers, \(H=\lfloor e^{Ck}\rfloor\),
\(z=\sqrt H\), \(W=k\log k\), \(Y=e^{W/2}\). Let \(P\) be the primes
through \(z\). Take any positive \(d\) divisible by all primes through \(k\)
with \((k-1)d\le H/2\). Set \(J=(z,H-(k-1)d]\cap\mathbb Z\).
For \(p\in P\), \(I_p(n)\) indicates divisibility of some \(n+jd\),
\(0\le j<k\), by \(p\). Put
\[
 v_p=\begin{cases}1/p&p\mid d,\\ k/p&p\nmid d,\end{cases}
 \qquad g_p=\frac{v_p-I_p}{1-v_p},\qquad
 \delta=\prod_{p\in P}(1-v_p),\quad
 U_D=H^{-1}\sum_{n\in J}\prod_{p\in D}g_p(n).
\]
Supports \(D\subseteq P\) have product \(q(D)=\prod_{p\in D}p\), including
the empty product. For any \(A\subseteq P\) define
\[
 Z_G=\sum_{D\setminus A=G}U_D,\qquad
 Z_G^>=\sum_{\substack{D\setminus A=G\\q(D)>Y}}U_D
 \qquad(G\subseteq P\setminus A).
\]
Uniformly in \(A,d\), for all sufficiently large \(k\),
\[
 \sum_G |Z_G^>|\le e^{3W/4}
 \quad\Longleftrightarrow\quad
 \forall n\in J\ \exists p\in A:\ I_p(n)=1.
\]

## Proof

Two estimates set the scale. First \(-\log\delta\ge(1-o(1))W\).
Indeed Mertens' reciprocal prime sum on \(2k<p\le z\) is
\(\log k-\log\log k+O_C(1)\), and the primes there dividing \(d\)
contribute at most \(\log H/(2k\log(2k))\) to that reciprocal sum.
Use \(-\log(1-v_p)\ge v_p\) on the remaining primes.

Second, \(\sum_{q(D)\le Y}|U_D|\le e^{(1/2+o(1))W}\).
Each \(g_p\) has zero mean and absolute sum \(2pv_p\) over a period,
since the hit residues are distinct when \(p\nmid d\). For \(D\ne\varnothing\)
remove full periods and bound the remainder by the absolute sum over one
period, \(q(D)\prod_{p\in D}2v_p\), by CRT. For
\(t=3\log\log k/\log k\) this gives an upper bound
\[
 1+H^{-1}Y^{1+t}\prod_{p\in P}(1+2v_p p^{-t}).
\]
The log product is at most \(2\sum_{p\le k}1/p+
2k(\log k)^{-3}\sum_{k<p\le z}1/p=o(k)\), as needed.

If \(A\) hits every start, each \(Z_G\) vanishes by the factor
\(\prod_{p\in A}(1+g_p(n))\). Subtracting the low products costs at most
the second estimate.

Otherwise choose a start \(n_0\) missed by \(A\). Set \(t_p=1\) except at
hits of \(n_0\), where \(t_p=-\min(b_p,1/b_p)\) with \(b_p=v_p/(1-v_p)\).
All \(|t_p|\le1\) and \(t_p=1\) on \(A\). For any \(n\), \(g_p(n)\) equals
either \(-1\) or \(b_p\), so \(1+t_pg_p(n)\ge0\). Expanding gives
\[
 \sum_G|Z_G|\ \ge\ \sum_G Z_G\prod_{p\in G}t_p
 =H^{-1}\sum_{n\in J}\prod_{p\in P}(1+t_pg_p(n))
 \ \ge\ \frac{1}{H\delta}
 \prod_{p:I_p(n_0)=1}\min(1,(1-v_p)/v_p).
\]
The last step evaluates the single \(n_0\) term. A loss occurs only at
\(k<p<2k\) with \(p\nmid d\), with factor \((p-k)/k\). For \(m\) such
hits the product is at least \(m!/k^m=e^{-o(k)}\), using distinct positive
distances and \(m=O(k/\log k)\) by PNT. Hence the grouped mass is at least
\(e^{(1-o(1))W}\). Removing the low products still leaves more than
\(e^{3W/4}\), proving the equivalence.

## A large group that still fails

Take all primes in \(P\) dividing \(d\), together with the entire band
\(e^{-C/4}z<p\le z\), as \(A\). Its log product is at least
\((1-e^{-C/4}+o(1))z\) by PNT. Yet \(A\) misses a start for every
allowed step once \(k\) is large.

Indeed write \(\rho=\varphi(d)/d\) and \(r=\omega(d)\), the number of
distinct prime divisors. We have \(r=O_C(k/\log k)\) by \(r!\le d\le H\),
so \(\rho\ge2^{-r}=e^{-o(k)}\). Inclusion-exclusion gives
\(|J|\rho+O(2^r)\) starts coprime to \(d\). For a band prime \(p\nmid d\)
there are \(k\) forbidden residue classes. By CRT and the same
inclusion-exclusion each contains \(|J|\rho/p+O(2^r)\) coprime starts.
The summed error \(O(kz2^r)\) is \(o(|J|\rho)\) since \(|J|\gg H\).
By PNT the band contains \((1-e^{-C/4}+o(1))z/\log z\) primes. Partial
summation on this fixed-ratio interval gives
\(k\sum_{\mathrm{band}}1/p=(C/4+o(1))k/\log z=1/2+o(1)\).
The union bound therefore leaves at least
\((1/2-o(1))|J|\rho\) starts missed by \(A\).

These starts can be composite. The lower bound uses a twist depending on
\(n_0\), so it gives no lower bound for the actual untwisted signed tail.
The next test for a proposed grouping is to identify which primes can
still carry such a twist. A promising estimate must control cancellation
across the remaining supports or exploit an independent arithmetic restriction.
