# A local nonnegative product and its bounded-color components

**Status.** Candidate transfer of [the bounded-color argument](erdos-200-bounded-colors.md). Audit `2e01decf6e1249c1` is **disputed**: both independent reports described the partial claims as valid and found no specific error, but both returned uncertain verdicts. It is therefore not recorded as two blind passes. It controls a labeled subfamily, not its complement, and does not solve Erdős 200. No novelty or formal-verification claim is made.

Fix \(C>1\), \(\lambda>1\), and \(N\le e^{Ck}\). Use the same triangle, \(Q=\prod_{p\le k}p\), slice lengths \(L_m\), triangle size \(X\), low-prime indicator \(f_L\), and high prime set \(\mathcal H=\{p:\lambda k<p\le y\}\) as in the bounded-color note. The upper cutoff \(y\ge\lambda k\) may grow with \(k\). Put
\[
\tau_p=\frac{k-1}{p^2+k-1},\qquad
q=\left\lceil\frac{(2C+2)k}{\log k}\right\rceil,\qquad
\eta_p=\tau_p^q.
\]
For each high prime define \(o_p=\mathbf1_{p\mid a,m}\) and
\[
h_p=(1-o_p)\frac{1+(k-1)/p^2-\sum_{i<k}\mathbf1_{p\mid n_i}}
                       {1+(k-1)/p^2},\qquad
H_q=f_L\prod_{p\in\mathcal H}h_p^q.                  \tag{1}
\]

## Pointwise and period-mean approximation

For \(p>k\), either no line is hit, exactly one is hit, or \(p\mid a,m\) and all are hit. Thus \(h_p\) equals \(1\), \(\tau_p\), or \(0\), respectively. If \(F\) is the full sifted indicator, then pointwise
\[
0\le H_q-F\le(\lambda^2k)^{-q}.                       \tag{2}
\]
The triangle has at most \(NB\le\exp((2C-1+o(1))k)\) pairs, so
\[
\sum_{\rm triangle}(H_q-F)\le e^{-3k+o(k)}.           \tag{3}
\]

At fixed \(m\), the local mean of \(h_p^q\) is \(1-1/p\) when \(p\mid m\), and \(1-k/p+(k/p)\eta_p\) otherwise. Let \(c_m\) be the full sieve's fixed-row period density. Since \(\tau_p\le(\lambda^2k)^{-1}\) and \(\rho_{m,p}\ge1-1/\lambda\),
\[
\sum_{\substack{p\in\mathcal H\\p\nmid m}}
\frac{(k/p)\eta_p}{\rho_{m,p}}
\ll_\lambda (\lambda^2k)^{-(q-1)}
 \sum_{p>\lambda k}\frac{k^2}{p^3}
\ll_\lambda e^{-\Omega_C(k)}.                         \tag{4}
\]
The last sum is bounded even over all integers above \(\lambda k\), so (4) and
\(\mathbb E_{a\bmod M}H_q=c_m(1+O(e^{-\Omega_C(k)}))\) hold uniformly in \(m\) and \(y\); the excess over \(c_m\) is nonnegative. Here \(M=\prod_{p\le y}p\).

## Joint local expansion

Put \(A_p=1-\eta_p\), \(B_p=k(1-\eta_p)-1\), and write \(I_{p,i}=\mathbf1_{p\mid n_i}\). Then, including at the common origin,
\[
h_p^q=1-A_p\sum_{i<k}I_{p,i}+B_po_p,\qquad
0\le A_p\le1,\quad |B_p|\le k.                       \tag{5}
\]
Its mean over \((a,m)\bmod p\) is
\[
\bar h_p=1-\frac{kA_p}{p}+\frac{B_p}{p^2}
=\rho_p+\frac{k(p-1)}{p^2}\eta_p,\quad
\rho_p=1-\frac{k}{p}+\frac{k-1}{p^2}.                 \tag{6}
\]
In particular \(\bar h_p\ge\rho_p\ge1-1/\lambda\). Centering gives
\[
h_p^q=\bar h_p
-A_p\sum_{i<k}\left(I_{p,i}-\frac1p\right)
+B_p\left(o_p-\frac1{p^2}\right).                   \tag{7}
\]
For \(u,v\bmod p\), its joint Fourier transform is
\[
\widehat{h_p^q}(u,v)=\mathbf1_{u=v=0}
-\frac{A_p}{p}\#\{0\le i<k:v=iQu\pmod p\}
+\frac{B_p}{p^2}.                                      \tag{8}
\]

If \(y=k^J\), \(J\ge2\), write \(\ell=\log J\). The usual reciprocal-prime and square-tail estimates, uniform in the upper endpoint, together with (4)–(6), give
\[
\log\prod_{p\in\mathcal H}\bar h_p
=-k\ell+O_\lambda(k/\log k)+e^{-\Omega_C(k)}.         \tag{9}
\]
The final exponential term may equally be absorbed into the big-O term. All \(O_\lambda\) constants below are independent of \(q\), \(J\), and the growing color cutoff.

## Bounded-color transfer

Expand the product in (1) by (7). A nonempty-high-support labeled component chooses at each selected prime either a centered line term, with its term index as its color, or a centered-origin term. Fix an integer \(1\le t\le k\), and retain components using at most \(t\) line colors and arbitrarily many origin factors.

The divisor argument in the bounded-color note applies verbatim: for a selected origin divisor \(d_0\) and line divisors with at most \(t\) colors, the combined modulus is at most \(N^t\) whenever the corresponding congruences have a triangle solution; the weighted count is at most \(X+BN^t\). Dropping \(f_L\) only after taking absolute values, and counting at most \(k^t\) ordered palettes and \(t^{|S|}\) line assignments, bounds the total absolute component contribution by
\[
\left(\prod_{p\in\mathcal H}\bar h_p\right)k^t(X+BN^t)
\prod_{p\in\mathcal H}\left[
1+\frac{2tA_p}{p\bar h_p}+
  \frac{2|B_p|}{p^2\bar h_p}\right].                \tag{10}
\]
The corresponding pure-origin bound uses \(X+B^2=O(X)\) and no palette. Since \(A_p\le1\), \(|B_p|\le k\), \(\bar h_p\ge1-1/\lambda\),
\[
\log\prod_{p\in\mathcal H}\left[
1+\frac{2tA_p}{p\bar h_p}+\frac{2|B_p|}{p^2\bar h_p}\right]
=O_\lambda(t\ell+1/\log k).                          \tag{11}
\]
For \(y=k^J\), (9)–(11) bound (10) by
\[
\exp\!\left(\bigl[(t+1)C-1-\ell\bigr]k
+O_\lambda\!\left(\frac{k}{\log k}+t\ell+t\log k+1\right)+o(k)\right).
\tag{12}
\]
This is an upper bound, and the \(o(k)\) accounts for \(\theta(k)=k+o(k)\). In particular, since only \(N\le e^{Ck}\) is assumed, the estimates for \(B\) and \(X\) used here are upper bounds, not asserted asymptotic equalities. Empty high support is deliberately excluded from the claimed component family; including it in (10) only strengthens the upper bound. It can be treated separately by its period mean.

In particular, the near-boundary choice
\[
t=\left\lfloor\frac{\log k-2\log\log k}{C}\right\rfloor,
\qquad \ell=C(t+1),\qquad y=k^{e^\ell}
\]
has \(\log y=O(k/\log k)=o(k)\) and bounds the nonempty-support components with at most \(t\) colors by \(e^{-k+o(k)}\). The same rate holds if \(y=N^\theta\) and \(\log N\asymp k\), \(1/2<\theta<1\), since then \(\ell=\log(\log y/\log k)=\log k-\log\log k+O(1)\), giving an even larger margin. For \(t=0\), pure-origin components cost at most \(e^{(2C-1-\ell)k+o(k)}\).

## Scope

Equation (3) means that, for large \(k\), \(\sum H_q<1\) is equivalent to \(\sum F=0\) on this fixed triangle: if a survivor exists it contributes one; otherwise the entire difference is \(o(1)\). Thus local approximation and the bounded-color transfer do not themselves settle the lattice count. The remaining labeled components use more than \(t\) line colors. This product has unrestricted Fourier support; no lattice discrepancy bound for that complement is claimed.
