# Prime-band budgets for endpoint Fourier supports

**Status.** Candidate developed by the analytic agent and checked
non-blind by the structural agent. Audit `b880711e1480420b` is
**disputed**: one report passed the stated partial claims; the other
accepted their calculations but returned a gap because the explicitly
excluded dense complement remains uncontrolled. This is not recorded as
two blind passes. These bounds group exact Fourier supports; they do not
control the dense complement or solve Erdős 200.

Fix \(C>1\), \(c_0>0\), \(1/2<\theta<1\), and a prime endpoint \(e^{c_0k}\le M\le e^{Ck}\). Put \(y=M^\theta\), \(Q=\prod_{p\le k}p\), and let \(1\le B\le M/((k-1)Q)\). If the actual bound gives \(B=0\), there is no interval. The fixed-endpoint sieve has density
\[
\Delta=\prod_{k<p\le y}\rho_p,\qquad \rho_p=1-\frac{k-1}{p},\qquad
\log\Delta=-k\log k+k\log\log k+O_{C,c_0,\theta}(k). \tag{1}
\]
At each \(p\), its \(k-1\) bad residues are \(M(jQ)^{-1}\pmod p\), \(1\le j<k\); they are distinct, and \(p\nmid M\).

## Exact support and finite-band budget

For nonzero \(r\bmod p\), completion and the Weil bound for Kloosterman sums give
\[
|\widehat f_p(r)|\le \frac{K\min(k,\sqrt p\log p)}p,
\qquad w_p=\frac{K\min(k,\sqrt p\log p)}{\rho_p},
\]
with absolute \(K\ge1\), uniformly in endpoint and frequency. For a nonempty exact support \(S\), put \(q=\prod_{p\in S}p\). CRT factors its coefficients, and
\[
\sum_{1\le r<q}\left|\sum_{m=1}^B e(rm/q)\right|
\ll q(1+\log B),                                       \tag{2}
\]
including \(B\ge q\) and \(B=1\). Summing numerators before supports gives
\[
|E_S|\ll\Delta(1+\log B)\prod_{p\in S}w_p.             \tag{3}
\]
Here \(E_S\) is the signed interval contribution of all frequencies with exact support \(S\); the global zero frequency has empty support and is excluded.

Let \(\mathcal P_1,\ldots,\mathcal P_h\) be finitely many disjoint sets of sieve primes, let \(t_i\ge0\), and choose \(A_i\ge\sum_{p\in\mathcal P_i}w_p\). For nonempty supports \(S\subseteq\bigcup_i\mathcal P_i\) with \(|S\cap\mathcal P_i|\le t_i\), (3) and the elementary-symmetric inequality imply
\[
\left|\sum_S E_S\right|
\ll\Delta(1+\log B)\prod_{i=1}^h\sum_{r=0}^{t_i}\frac{A_i^r}{r!}. \tag{4}
\]
Supports containing primes outside the chosen union are not included. A sufficient uniform criterion is that the endpoint-uniform limsup of the logarithm of the product in (4), divided by \(k\log k\), be strictly below one. More precisely, the logarithm of the whole right side tending uniformly to \(-\infty\) suffices.

## All small conductors and a Parseval strengthening

Every nonzero conductor \(q\le B\) is controlled without any band restriction. Use \(w_p^{\rm triv}=(k-1)/\rho_p\le kp\): since \(p\mid q\) implies \(p>k\),
\[
\prod_{p\mid q}w_p^{\rm triv}\le k^{\omega(q)}q\le q^2\le B^2.
\]
At most \(B\) conductors occur, so (1)–(2) bound their total contribution by \(O(\Delta(1+\log B)B^3)=o(1)\).

For exact support \(S\) with \(q>B\), CRT Parseval and \(B<q\) give
\[
\sum_{r\bmod q\atop\text{exact support }S}|\widehat F(r/q)|^2
=\Delta^2\prod_{p\in S}\frac{(k-1)/p}{\rho_p},\qquad
\sum_{r\bmod q}\left|\sum_{m=1}^B e(rm/q)\right|^2=qB.
\]
Hence
\[
|E_S|\le\Delta\sqrt B\prod_{p\in S}v_p,\qquad
v_p=\sqrt{\frac{k-1}{\rho_p}}.                       \tag{5}
\]
Equation (4) has a second form on \(q>B\): replace \(w_p\) by \(v_p\) and the prefactor by \(\Delta\sqrt B\), then add the already-negligible contribution of all \(q\le B\). Cauchy is applied per grouped support, not globally to all frequencies.

## Three-band example

Fix \(0<\varepsilon<1\), \(0<a<1\), and \(\alpha,\delta,\beta\ge0\). Split at \(P_0=k^{2-\varepsilon}\), \(Y_1=e^{k^a}\), and impose
\[
|S\cap(k,P_0]|\le\lfloor\alpha k\rfloor,\quad
|S\cap(P_0,Y_1]|\le\lfloor\delta k^{1-a}\log k\rfloor,\quad
|S\cap(Y_1,y]|\le\lfloor\beta\log k\rfloor.
\]
For the Weil budget, counting integer gaps near \(k\) gives \(\sum_{k<p\le2k}w_p\ll k^{3/2}(\log k)^2\); the remaining primes up to \(P_0\) give \(\sum_{k<p\le P_0}w_p\le k^{3-3\varepsilon/2+o(1)}\). Above \(P_0\), \(w_p\ll k\); use band sums \(O(k e^{k^a})\) and \(O(k e^{\theta Ck})\). The product in (4) costs at most
\[
\exp\!\left(\bigl[\alpha(2-3\varepsilon/2)+\delta+\beta\theta C+o(1)\bigr]k\log k\right),
\]
so the sector is \(o(1)\) uniformly when
\[
\alpha(2-3\varepsilon/2)+\delta+\beta\theta C<1.     \tag{6}
\]

For the Parseval budget, the small-band weights obey \(\sum_{k<p\le P_0}v_p\ll k^{5/2-\varepsilon}\): near \(k\), sum \(k/\sqrt{p-k+1}\) over integer gaps; above \(2k\), each weight is \(O(\sqrt k)\). The other bands cost \(O(\sqrt k e^{k^a})\) and \(O(\sqrt k e^{\theta Ck})\). Applying (5), the factorial bound, and the negligible \(q\le B\) estimate controls the same sector when
\[
\alpha(3/2-\varepsilon)+\delta+\beta\theta C<1.     \tag{7}
\]
For fixed \(0<\varepsilon<1\), (7) improves (6). Any fixed number of subexponential bands can be budgeted similarly. Supports violating the budgets remain open and may carry the interval discrepancy.

## A zero-difference diagnostic

At \(m=0\), outside the positive-difference interval, every local indicator equals one. Thus the pointwise value of the exact-support projection is
\[
F_S(0)=\Delta\prod_{p\in S}\frac{(k-1)/p}{\rho_p}
=\prod_{p\in S}\frac{k-1}{p}\prod_{p\notin S}\rho_p.
\tag{8}
\]
These values are nonnegative and sum to one: they form an independent Bernoulli support distribution with means \((k-1)/p\). Uniformly in the endpoint range, its expected size is
\[
\mu=\sum_{k<p\le y}\frac{k-1}{p}
=k\log k-k\log\log k+O_{C,c_0,\theta}(k).
\]
For any fixed \(L>0\), Chernoff gives
\[
\Pr(|S|\le Lk)\le
\exp\!\left(-\mu+Lk+Lk\log\frac{\mu}{Lk}\right)
=\exp(-(1+o(1))k\log k).                              \tag{9}
\]
The three-band budgets above allow only \(O(k)\) total primes, so almost all of the signal at this degenerate point lies outside them. This is a pointwise diagnostic only: \(m=0\) is excluded from the actual interval, and (8)–(9) do not bound any \(m\ge1\).
