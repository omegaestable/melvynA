# A joint square majorant and its zero-start-frequency sector

**Status.** This is an unreviewed partial argument developed by the analytic
agent and checked non-blind by the structural agent. It does not prove
Erdős 200. It uses the local-density estimate and notation in
[the zero-mode note](erdos-200-zero-mode.md), including its disputed audit
status. No local Lean verification or novelty claim is made.

The frozen partial candidate in audit `bd0d9b33b7084dc3` received one
accepting report and one gap report, so its disposition is **disputed**.
The objection questions whether the CRT projection really has period
\(U\prod_{p\in T}p\). The candidate explicitly defines the low primes as
those at most \(\lambda k\), retains their coordinates and those in \(T\),
and averages the remaining high-prime coordinates; under that stated rule,
the proposed period follows. The reports therefore disagree about a
load-bearing step, and neither the candidate nor later strengthening is
recorded as having two blind passes. The audit assumes the displayed
fixed-row density bounds rather than independently proving them.

Fix \(C>1\), \(J>1\) with \(\log J>2C-1\), and \(\lambda>1\). Let
\(N=\lfloor e^{Ck}\rfloor\), \(y=k^J\),
\(Q=\prod_{p\le k}p\), \(M=\prod_{p\le y}p\),
\(B=\lfloor(N-2)/((k-1)Q)\rfloor\), and
\(L_m=N-(k-1)Qm-1\). For each \(p\le y\), let \(f_p(a,m)\) be the
indicator that no \(a+iQm\), \(0\le i<k\), is divisible by \(p\).
Write \(\bar\rho_p\) for its mean over \((a,m)\bmod p\), and
\(\rho_{m,p}\) for its mean over \(a\bmod p\) at fixed \(m\). For
\(p>k\), direct counting gives
\[
\bar\rho_p=(1-1/p)(1-(k-1)/p),\qquad
\rho_{m,p}=\begin{cases}1-1/p,&p\mid m,\\1-k/p,&p\nmid m.\end{cases}
\tag{1}
\]
For \(p\le k\), both densities are \(1-1/p\). Put
\(c_m=\prod_{p\le y}\rho_{m,p}\) and
\(Z=\sum_{m\le B}L_m c_m\). The earlier density calculation gives
\(Z=\exp((2C-1-\log J+o(1))k)=o(1)\).

Split primes into low \(p\le\lambda k\) and high \(p>\lambda k\).
Choose fixed \(R>e(1+\log J)\), put \(r=\lfloor Rk\rfloor\), and choose
\(c>0\) small enough that the factorial-moment bound below is at most
\(\varepsilon_k=e^{-ck}\). With \(\bar\beta_p=1-\bar\rho_p\), define
\[
g_p(a,m)=\frac{f_p(a,m)-\bar\rho_p}{\bar\rho_p},\qquad
P=f_{\rm low}\prod_{p\,\rm high}\bar\rho_p
 \sum_{\substack{S\subseteq\mathrm{high}\\|S|\le r}}\prod_{p\in S}g_p,
\qquad W=\frac{P^2}{(1-\varepsilon_k)^2}.
\tag{2}
\]
The high-prime Bernoulli mean \(\sum\bar\beta_p\le(1+\log J)k\)
eventually. At a survivor, \(P\) is the probability that the corresponding
independent Bernoulli sum is at most \(r\), hence is at least
\(1-\varepsilon_k\). Thus \(W\) is nonnegative and majorizes the full
\(y\)-sieve indicator on every residue pair. Joint CRT orthogonality also
gives \(\mathbb E_{a,m}W=(1+O(\varepsilon_k))\prod\bar\rho_p\).

## All modes with zero start frequency

The substantive claim is the uniform estimate
\[
\mathbb E_{a\bmod M}W(a,m)
\le e^{O_{C,\lambda}(k/\log k)}c_m\qquad(1\le m\le B).
\tag{3}
\]
For a high prime write
\[
\Delta_p=\rho_{m,p}/\bar\rho_p-1,\qquad
h_p=(f_p-\rho_{m,p})/\rho_{m,p}.
\]
Then \(g_p=(1+\Delta_p)h_p+\Delta_p\). If \(p\nmid m\), (1) gives
\(|\Delta_p|\ll_\lambda k/p^2\); the total is \(O_\lambda(1/\log k)\).
If \(p\mid m\), there are \(O_C(k/\log k)\) such high primes and each
\(|\Delta_p|=O_\lambda(1)\). Therefore
\(D_m:=\sum_{p\,\rm high}|\Delta_p|=O_{C,\lambda}(k/\log k)\),
uniformly in \(m\).

Expanding the truncated high-prime sum in the conditionally centered
basis \(\prod_{p\in T}h_p\), the coefficient of each \(T\) has absolute
value at most \(e^{2D_m}\). Conditional CRT orthogonality yields
\[
\mathbb E_a\left(\sum_{|S|\le r}\prod_{p\in S}g_p\right)^2
\le e^{4D_m}\prod_{p\,\rm high}\frac1{\rho_{m,p}}.
\]
The ratio of the joint and conditional high-density products is
\(e^{O_\lambda(D_m)}\). Multiplying by the conditional low density and
the normalization in (2) gives (3).

Let \(W_0(m)=\mathbb E_{a\bmod M}W(a,m)\). This projection is the entire
Fourier sector with zero frequency in \(a\), including nonzero
frequencies in \(m\). Equation (3) therefore gives the actual-triangle
contribution
\[
\sum_{m\le B}L_m W_0(m)
\le e^{O(k/\log k)}Z=o(1).
\tag{4}
\]
This is not an estimate for the remaining nonzero-\(a\)-frequency
sector, which is still needed to bound the actual triangle sum.

The structural agent proposed a stronger conditional-mean estimate, which
the analytic agent checked non-blind:
\[
\mathbb E_{a\bmod M}W(a,m)
=c_m\bigl(1+O(e^{-c_1k})\bigr)
\tag{4a}
\]
uniformly for \(m\le B\), for some fixed \(c_1>0\). Here is the
derivation. Put \(A_p=1+\Delta_p\) and
\(A_*=\prod_{p\,\rm high}A_p=\rho_{H,m}/\rho_H\). In the
conditionally centered basis \(\prod_{p\in T}h_p\), every coefficient
of the **untruncated** high product \(\prod_p(1+g_p)\) is exactly
\(A_*\). For the truncated sum in (2), the coefficient of \(T\) is
\[
\left(\prod_{p\in T}A_p\right)
 \sum_{\substack{V\subseteq\mathrm{high}\setminus T\\|V|\le r-|T|}}
 \prod_{p\in V}\Delta_p,
\]
with value zero when \(|T|>r\). Choose fixed \(\eta>0\) with
\(R-\eta>\log J\). If \(|T|\le r-\eta k\), the omitted subset tail,
relative to \(A_*\), is at most
\(e^{O(D_m)}(eD_m/(\eta k))^{\eta k}
=e^{-\Omega(k\log\log k)}\). For larger \(|T|\), the relative
coefficient error is at most \(e^{O(D_m)}\), while the normalized squared
conditional-basis norms form a Bernoulli product law of mean
\((\log J+o(1))k\). Chernoff's inequality bounds the latter set's total
norm mass by \(e^{-\Omega(k)}\). CRT orthogonality therefore gives
\[
\mathbb E_a(P-F)^2\le c_m e^{-\Omega(k)},\qquad
F=\prod_{p\le y}f_p.
\]
Here the untruncated product is exactly \(F\). Cauchy–Schwarz and the
normalization in (2) imply (4a).

Since \(W-F\ge0\), (4a) also bounds **each** individual
\(a\)-Fourier coefficient of \(W-F\) by \(c_m e^{-\Omega(k)}\).
There are vastly more coefficients than this estimate alone can sum;
it is a spectral approximation, not a pointwise estimate on the actual
triangle. This strengthening has not received blind review.

## Low start-frequency support, with all difference frequencies retained

The host proposed, and the analytic and structural agents checked non-blind,
a further projection. Assume \(1<\lambda<K:=\log J-C+1\). Fix an actual
row \(m\) and average **only the \(a\)-coordinates** at high primes outside
a set \(T\); retain \(m\) and all its residue dependence. The resulting
function is nonnegative, has mean \(W_0(m)\), and has an \(a\)-period
dividing \(U\prod_{p\in T}p\), where
\(U=\prod_{p\le\lambda k}p\). Its incomplete-interval discrepancy is
therefore at most \(U\prod_{p\in T}p\,W_0(m)\), since both the actual
and expected remainder are bounded by the mass of one full period.

Möbius inversion over \(T\) groups the nonzero \(a\)-frequencies by their
**exact high \(a\)-support** \(S\); local frequencies in \(m\) remain
unrestricted, including at primes outside \(S\). The contribution in row
\(m\) from one such group is bounded in absolute value by
\[
U W_0(m)\prod_{p\in S}(1+p).
\tag{5}
\]
The empty group means nonconstant \(a\)-frequencies supported only on low
primes; the constant \(a\)-frequency was already included in (4).

For fixed \(0<\delta<(K-\lambda)/(2J-1)\), let
\(t=\lfloor\delta k/\log k\rfloor\). Summing (5) over
\(|S|\le t\), using the elementary-symmetric estimate from
[the zero-mode note](erdos-200-zero-mode.md), and then using (3), gives
\[
\exp\bigl((\lambda+(2J-1)\delta-K+o(1))k\bigr)=o(1).
\tag{6}
\]
Similarly, for \(0<\kappa<(K-\lambda)/2\), summing over groups whose
high \(a\)-conductor is at most \(e^{\kappa k}\) gives
\(\exp((\lambda+2\kappa-K+o(1))k)=o(1)\). These are bounds after
grouping the signed \(a\)-frequencies, not bounds on the sum of their
individual absolute coefficients.

Every monomial in (2) uses at most \(r\) high prime coordinates, so the
square \(W\) has at most \(2r\) high coordinates in its combined
\((a,m)\)-support, and hence at most \(2r\) in its high \(a\)-support.
Thus the unestimated nonzero-\(a\)-frequency part has high \(a\)-support
in the intermediate band \(t<|S|\le2r\); if the conductor bound is also
removed, its high \(a\)-conductor exceeds \(e^{\kappa k}\). The overlap
is controlled by the same absolute group bounds. This projection does not
average the \(m\)-coordinates; doing so would instead select a different
joint-support family. These estimates await blind review.

## The remaining bilinear structure

For \(p>k\), the local two-variable Fourier transform with convention
\(e_p(t)=e^{2\pi i t/p}\) is
\[
\widehat f_p(u,v)=\mathbf1_{u=v=0}
 -\frac1p\#\{0\le i<k:v=iQu\pmod p\}
 +\frac{k-1}{p^2}.
\tag{7}
\]
This follows by inclusion–exclusion for the \(k\) forbidden lines, which
meet only at \((0,0)\). Thus nonzero frequencies distinguish the resonant
slopes \(v=iQu\) from the others.

For a Fourier character \(e_q(ua+vm)\) with \(u\not\equiv0\pmod q\),
write \(H=(k-1)Q\) and \(D_B(\xi)=\sum_{m=1}^B e^{2\pi i m\xi}\).
The triangular sum has the exact boundary decomposition
\[
\frac{e_q(2u)}{1-e_q(u)}
\left[D_B(v/q)-e_q((N-1)u)D_B((v-Hu)/q)\right].
\tag{8}
\]
A signed estimate for the resulting nonzero-start-frequency sum at these
specific endpoints is the open obligation. It must not be assumed uniform
in translated endpoints: CRT provides translations with a survivor even
when the periodic mean is small. These claims await blind review.
