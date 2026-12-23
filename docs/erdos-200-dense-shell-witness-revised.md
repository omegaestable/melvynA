# A positive-interval dense-shell witness: revised interval range

**Status.** Revised candidate, separate from the earlier version. Audit
`4236e14a62b94963` is **disputed**: one report passed, while the other
returned uncertain despite finding no specific error. It is not recorded
as two blind passes. The candidate constructs a nonsurvivor under the
interval-length hypothesis below; it does not bound the signed aggregate,
produce a prime progression, or solve Erdős 200.

Fix \(1/2<\theta<1\) and \(C>1\). Let \(M\le e^{Ck}\) be prime, let \(y=M^\theta\), and put
\[
Q=\prod_{p\le k}p,\qquad
B=\left\lfloor\frac{M-\lfloor y\rfloor-1}{(k-1)Q}\right\rfloor,
\qquad n_j(m)=M-jQm\quad(0\le j<k).
\tag{1}
\]
Assume throughout that \(B\ge1\) and, for a fixed \(a>C/(e-1)\),
\[
\log B\ge a k/\log k.                                \tag{1a}
\]
For \(1\le m\le B\), every \(n_j(m)>y\). The conclusions are uniform along endpoint sequences satisfying these hypotheses. In particular, (1a) holds eventually when \(\log B/(k/\log k)\to\infty\), including when \(M\ge e^{(1+\eta)k}\) for any fixed \(\eta>0\).

For each \(k<p\le y\), let \(f_p(m)\) be the indicator that no \(n_j(m)\) is divisible by \(p\), put \(\beta_p=(k-1)/p\), \(\rho_p=1-\beta_p\), and \(\Delta=\prod_p\rho_p\). Define
\[
h_S(m)=\Delta\prod_{p\in S}\frac{f_p(m)-\rho_p}{\rho_p},\quad
H_{m,s}=\sum_{|S|=s}h_S(m),\quad
b(m)=\#\{p:f_p(m)=0\}.
\]
Set
\[
\mu=\sum_{k<p\le y}\beta_p
=k\log k-k\log\log k+O_{C,\theta}(k),\quad
u=\lfloor\mu-\mu^{2/3}\rfloor,\quad v=\lceil\mu+\mu^{2/3}\rceil.
\tag{2}
\]

**Claim.** There is an actual \(m_*\in[1,B]\) with \(1\le b(m_*)\le(1+C/a+o(1))k\log k\) such that
\[
\sum_{s=u}^vH_{0,s}=1-O(\mu^{-1/3}),\qquad
\left|\sum_{s=u}^vH_{m_*,s}\right|
\ll\frac1{\sqrt{k\log k}}.                           \tag{3}
\]
The first equality concerns the excluded zero-difference point \(m=0\); the second concerns an admissible positive \(m_*\). The latter is a nonsurvivor.

## A positive progression with controlled bad-prime count

For large \(k\), choose a prime \(p_0\in(2k,3k]\); it lies below \(y\), and (1a) gives \(B\gg p_0\). Fix the nonzero residue \(m\equiv MQ^{-1}\pmod{p_0}\) in \([1,B]\), so \(p_0\mid n_1(m)\). Let \(L\) be the number of such \(m\); then \(L\asymp B/p_0\). Set
\[
z=\min(y,B/k^4),\quad b_{\le z}(m)=\#\{k<p\le z:f_p(m)=0\},\quad
\mu_z=\sum_{k<p\le z}\beta_p.
\]
The condition \(B\ge1\) gives \(M>(k-1)Q\), hence \(\log y\ge(\theta+o(1))k\). Together with (1a) this gives \(z\gg k\) and
\[
\log z\ge(a+o(1))k/\log k.                            \tag{4}
\]
For each \(p\le z\), \(p\ne p_0\), the \(k-1\) forbidden residues are distinct and stepping by \(p_0\) permutes residues modulo \(p\). Summing the individual averages yields
\[
\frac1L\sum_{\substack{1\le m\le B\\m\equiv MQ^{-1}\ (p_0)}}b_{\le z}(m)
=\mu_z+1-\beta_{p_0}+O\!\left(\frac{k\pi(z)}L\right),
\quad \frac{k\pi(z)}L\ll\frac{k p_0 z}{B}=O(k^{-2}). \tag{5}
\]
Choose \(m_*\) in this class with \(b_{\le z}(m_*)\le\mu_z+2\le\mu+2\). The distinct bad primes above \(z\) divide the product of the terms, at most \(M^{k-1}\), so by (4)
\[
b_{>z}(m_*)\le\frac{(k-1)\log M}{\log z}
\le(C/a+o(1))k\log k.
\]
Therefore \(1\le b(m_*)\le(1+C/a+o(1))k\log k\). Since \(n_1(m_*)>y\ge p_0\), the bad divisor is proper.

## Dense-shell comparison

At \(m=0\), all local indicators are one. The \(h_S(0)\) are exactly the probabilities of independent Bernoulli supports with means \(\beta_p\). Their support-size variance is at most \(\mu\), so Chebyshev gives the first part of (3).

For any nonsurvivor with \(b\ge1\), let \(G(z)=\prod_{p\ \mathrm{good}}(\rho_p+\beta_pz)\). The exact support generating function is
\[
\sum_s H_{m,s}z^s=(1-z)^b\prod_{p\ \mathrm{bad}}\rho_p\,G(z).
\tag{6}
\]
Hence every contiguous band sum is the product of \(\prod_{p\ \mathrm{bad}}\rho_p\le1\) and the difference of two coefficients of \((1-z)^{b-1}G(z)\).

The variance of the good-prime Bernoulli sum is \(\sigma^2=(1+o(1))\mu\), uniformly for actual \(m\). Indeed, the full variance differs from \(\mu\) by \(\sum_p\beta_p^2=O(k/\log k)\). Bad primes up to \(k^2\) have total \(\beta\)-mass \(O(k)\); above \(k^2\), the product-of-terms bound gives \(O_C(k^2/\log k)\) bad primes, each of \(\beta\)-mass at most \(1/k\). Thus the total removed mass is \(O_C(k)\).

Fourier inversion and \(|G(e^{it})|\le e^{-2\sigma^2\sin^2(t/2)}\) show that if \(b=1\), every coefficient of \(G\) is \(O(1/\sigma)\). Since \(a>C/(e-1)\), choose fixed \(r_0\) with \(1+C/a<r_0<e\). The constructed \(m_*\) satisfies \(b-1\le r_0\sigma^2<4\sigma^2\) eventually, and for \(b\ge2\) and any integer coefficient index \(n\),
\[
\left|[z^n](1-z)^{b-1}G(z)\right|
\le\left(\frac{b-1}{e\sigma^2}\right)^{(b-1)/2}.
\tag{7}
\]
This is the supremum of \((4x)^{(b-1)/2}e^{-2\sigma^2x}\) on \(0\le x\le1\). The logarithm of the right side is convex in \(b-1\); on \([1,r_0\sigma^2]\) its maximum occurs at an endpoint. These values are \(O(1/\sigma)\) and \((r_0/e)^{r_0\sigma^2/2}=o(1/\sigma)\), respectively. Applying (6) to the band in (2) proves the second part of (3).

## Scope

Equation (3) refutes a uniform approximation that transfers this dense-shell value from \(m=0\) to every positive point in the actual interval under (1a). It does not say the shell sum has one sign across \(m\), bound its aggregate, or establish the existence or nonexistence of a sifted survivor. The argument gives no conclusion when \(\log B\) is below the stated constant multiple of \(k/\log k\).
