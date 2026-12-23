# Inactive divisor terms in the many-color remainder

**Status:** unreviewed partial calculation. This is a lower bound for a specific family of elementary divisor-selection pieces, not for fully centered labeled components, individual Fourier coefficients, a signed discrepancy, or prime progressions. It does not solve Erdős 200.

Fix \(C>1\) and \(1<\lambda<C\). Take
\[
t=\left\lfloor\frac{\log k-2\log\log k}{C}\right\rfloor,\quad
\ell=C(t+1),\quad J=e^\ell,\quad y=k^J,\quad
N=\lfloor e^{Ck}\rfloor.
\]
Then \(\log y=O(k/\log k)=o(k)\). Let \(Q=\prod_{p\le k}p\), \(U=\prod_{p\le\lambda k}p\), \(H=\{p:\lambda k<p\le y\}\), and
\[
B=\left\lfloor\frac{N-2}{(k-1)Q}\right\rfloor,\quad
L_m=N-(k-1)Qm-1,\quad X=\sum_{m\le B}L_m.
\]
The triangle has \(1\le m\le B\), \(2\le a\le N-(k-1)Qm\). Let \(f_{\rm low}(a,m)\) indicate avoidance of all primes at most \(\lambda k\), and put
\[
X_{\rm low}=\sum_{m\le B}\sum_{a=2}^{N-(k-1)Qm}f_{\rm low}(a,m).
\]
For \(p\in H\) write \(\rho_p=1-k/p+(k-1)/p^2\), \(\rho_H=\prod_{p\in H}\rho_p\), and \(g_p=(f_p-\rho_p)/\rho_p\), where \(f_p\) is the high-prime good indicator. Take
\[
r=\lceil2e\,k(1+\ell)\rceil,\quad \varepsilon=2^{-r},\quad
W=f_{\rm low}\frac{\rho_H^2}{(1-\varepsilon)^2}
 \sum_{\substack{S,T\subseteq H\\|S|,|T|\le r}}g_Sg_T.
\tag{1}
\]
This is the joint square majorant from the growing-color construction.

## A positive subfamily of elementary pieces

For \(p\in H\), let \(\ell_{p,i}=\mathbf1_{p\mid a+iQm}\) and \(o_p=\mathbf1_{p\mid a,\ p\mid m}\). The forbidden lines meet only at the origin, giving
\[
g_p=\rho_p^{-1}\left[-\sum_{i=0}^{k-1}(\ell_{p,i}-1/p)
 +(k-1)(o_p-1/p^2)\right].
\tag{2}
\]
In (1), retain only disjoint \(S,T\). At each chosen prime choose a line label and then its **inactive constant** from (2), namely \(+1/(p\rho_p)\). These elementary pieces are nonnegative; a selected line index is one of \(0,\dots,k-1\). Let \(\mathcal A_{>t}\) be the sum over the triangle of these pieces whose union of line labels has more than \(t\) distinct indices. No origin labels are retained in this particular subfamily.

Put \(w_p=k/(p\rho_p)\). If the color restriction and degree cutoffs are temporarily dropped, summing the line labels and disjoint placements gives the exact product
\[
\frac{X_{\rm low}\rho_H^2}{(1-\varepsilon)^2}
\prod_{p\in H}(1+2w_p).
\tag{3}
\]
Associate to each prime an independent placement in \(S\), in \(T\), or in neither, with probabilities \(w_p/(1+2w_p)\), \(w_p/(1+2w_p)\), and \(1/(1+2w_p)\). Each placement count has mean
\[
\sum_{p\in H}\frac{w_p}{1+2w_p}
=\sum_{p\in H}\frac{k}{p\rho_p+2k}
\le k\sum_{p\in H}\frac1p\le k(\ell+1)
\]
for large \(k\), by uniform Mertens estimates. The factorial-moment bound at \(r\ge2e k(\ell+1)\) makes the probability that either count exceeds \(r\) at most \(2\cdot2^{-r}\). Hence the cutoff retains a \(1-o(1)\) fraction of (3).

The product in (3) has no exponential loss beyond \(o(k)\). Indeed,
\[
\rho_H^2\prod_{p\in H}(1+2w_p)
=\prod_{p\in H}\left(\rho_p^2+\frac{2k\rho_p}{p}\right)
=\exp(-O_\lambda(k/\log k)).
\tag{4}
\]
To check the last estimate, set \(x=k/p\), \(z=(k-1)/p^2\), so each factor is \((1+z)^2-x^2\). Since \(p>\lambda k\), it is bounded away from zero by a constant depending on \(\lambda\), and its logarithm has magnitude \(O_\lambda(k^2/p^2)\). A dyadic prime-counting bound gives \(\sum_{p>\lambda k}k^2/p^2=O_\lambda(k/\log k)\), uniformly in the upper endpoint \(y\).

## The low-sifted triangle is large

At fixed \(m\), the CRT density of \(f_{\rm low}\) is bounded below by
\[
\prod_{p\le k}(1-1/p)\prod_{k<p\le\lambda k}(1-k/p)
\ge\exp(-O_\lambda(k/\log k)).
\]
For \(k<p\le2k\), the logarithmic cost is \(O(k/\log k)\): count \(p-k\le\sqrt k\) trivially and use Brun–Titchmarsh in dyadic shells for the rest. If \(\lambda>2\), the additional interval \((2k,\lambda k]\) costs \(O_\lambda(k/\log k)\). The small-prime product costs only \(O(\log\log k)\) in the logarithm.

For every \(m\le B/2\), \(L_m\ge N/2\). The start period is \(U=\exp((\lambda+o(1))k)=o(N)\), so complete periods give at least \((N/3)\exp(-O_\lambda(k/\log k))\) low-good starts in each such row for large \(k\). Since \(B=\exp((C-1+o(1))k)\),
\[
X_{\rm low}\ge\exp((2C-1)k-o(k)).
\tag{5}
\]

## Removing the bounded-color pieces

An ordered palette of \(t\) indices can be chosen in \(k^t\) ways, with repetitions and unused slots allowed. For any fixed palette, a prime may be absent or choose one of its \(t\) indices in either \(S\) or \(T\). Therefore the total untruncated placement weight of assignments using at most \(t\) colors is at most
\[
k^t\prod_{p\in H}\left(1+\frac{2t}{p\rho_p}\right).
\tag{6}
\]
The exponent of (6) is \(t\log k+O_\lambda(t\ell)=O((\log k)^2)\). On the other hand, from (4) and \(\log\rho_H=-k\ell+O_\lambda(k/\log k)\),
\[
\log\prod_{p\in H}(1+2w_p)=2k\ell+O_\lambda(k/\log k).
\]
Thus (6) is an \(o(1)\) fraction of the untruncated placement weight. The \(|S|,|T|\le r\) restriction removes only another \(o(1)\) fraction. Equations (3)–(5) imply
\[
\boxed{\displaystyle
\mathcal A_{>t}\ge\exp((2C-1)k-o(k)).}
\tag{7}
\]

The qualifier **elementary** is essential: (7) takes absolute values after selecting the inactive constant inside every centered line factor. The active divisor selections in the same centered labeled component can cancel these constants. Therefore (7) does not lower-bound the sum of absolute values of fully centered component triangle sums, nor the magnitudes of individual canonical Fourier modes. It only rules out a proof of negligibility that takes absolute values separately at this deeper divisor-selection stage. The estimate concerns the actual triangle; no claim about uniform translated shifts is made.
