# A positive-difference counterexample to uniform support transfer

**Status.** Elementary diagnostic developed by the analytic agent. Frozen
candidate SHA-256
`d726d85e4591cf0a6dfab491926f2d09d5eb04c7cfc41f787395d8b60bcb4715`
received two independent blind passes in audit `83c007e470b242e4`.
An explicit finite instance is checked in `tests/test_erdos200.py`. It
does not construct a sifted survivor, bound the aggregate interval
discrepancy, or solve Erdős 200.

Fix \(C>1\), \(\eta>0\), and \(1/2<\theta<1\). Let \(M\) be prime with
\[
e^{(1+\eta)k}\le M\le e^{Ck},\qquad
y=M^\theta,\qquad Q=\prod_{p\le k}p,\qquad
B=\left\lfloor\frac{M-\lfloor y\rfloor-1}{(k-1)Q}\right\rfloor.
\tag{1}
\]
The statement is conditional on such an endpoint existing. For large \(k\), \(B\ge1\), and for every \(1\le m\le B\) the terms \(n_j(m)=M-jQm\), \(0\le j<k\), exceed \(y\).

For every sieve prime \(k<p\le y\), the \(k-1\) forbidden values of \(m\bmod p\) are distinct and nonzero. Write
\[
f_p(m)=\mathbf1_{p\nmid\prod_{j<k}n_j(m)},\qquad
\beta_p=(k-1)/p,\quad\rho_p=1-\beta_p,\quad
\Delta=\prod_{k<p\le y}\rho_p.
\]
For a prime support \(S\), the sum of all Fourier terms with exactly that support is
\[
h_S(m)=\Delta\prod_{p\in S}\frac{f_p(m)-\rho_p}{\rho_p}. \tag{2}
\]
At \(m=0\), all \(f_p(0)=1\), so
\[
h_S(0)=\Delta\prod_{p\in S}\frac{\beta_p}{\rho_p}>0. \tag{3}
\]

## A positive admissible witness

Let \(T=\lfloor\min(B,y)\rfloor\). Since \(\log Q=(1+o(1))k\), \(y/M\to0\), and (1) holds, there is a fixed \(c>0\), depending only on \(\eta,\theta\), for which \(T\ge e^{ck}\) uniformly for large \(k\). Bertrand's postulate gives a prime \(p\in(T/2,T]\). Then \(p>k\), \(p\le y\), and \(p\le B\). Because \(p<M\) and \(p\nmid Q\), the residue
\[
m_0\equiv M Q^{-1}\pmod p,\qquad1\le m_0<p,
\]
is well-defined and lies in the actual positive interval \([1,B]\). It makes \(p\mid n_1(m_0)\); this term exceeds \(y\ge p\), so the divisor is proper. In particular \(m_0\) is **not** a sieve survivor.

For the singleton support \(S=\{p\}\), equations (2)–(3) give
\[
\frac{h_{\{p\}}(m_0)}{h_{\{p\}}(0)}
=-\frac{\rho_p}{\beta_p}
=-\frac{p-k+1}{k-1}
=-\exp(\Omega(k)).                                      \tag{4}
\]
Thus no uniform \(e^{o(k)}\)-factor comparison of individual support projections at \(m>0\) with their \(m=0\) values can hold, even at an actual prime endpoint and with every term above the roughness cutoff. The singleton projection itself is small; (4) is a relative counterexample, not a lower bound on the sum of the other supports or on the aggregate discrepancy.

## Exact signed multiplier and moments

Let independent Bernoulli variables \(X_p\) have means \(\beta_p\), indexed by the sieve primes. For fixed \(m\), let \(\mathcal B(m)=\{p:f_p(m)=0\}\), and set
\[
Z_m(X)=\prod_{p\in\mathcal B(m)}\left(1-\frac{X_p}{\beta_p}\right).
\]
For every support \(S\),
\[
h_S(m)=\Pr(\{p:X_p=1\}=S)\,
\prod_{p\in S\cap\mathcal B(m)}\left(1-\frac1{\beta_p}\right). \tag{5}
\]
If \(\mathcal B(m)\ne\varnothing\), independence gives the exact identities
\[
\mathbb E Z_m=0,\qquad
\mathbb E|Z_m|=\prod_{p\in\mathcal B(m)}2\rho_p,\qquad
\mathbb E Z_m^2=\prod_{p\in\mathcal B(m)}\frac{\rho_p}{\beta_p}. \tag{6}
\]
Under the normalized squared-weight law, a bad prime is selected with probability \(\rho_p\), rather than \(\beta_p\). Thus support concentration under the \(m=0\) Bernoulli law does not by itself control the signed multipliers at positive \(m\). The product of distinct bad primes divides \(\prod_{j=1}^{k-1}n_j(m)\le M^{k-1}\), so (6) implies the crude upper bound \(\mathbb E Z_m^2\le M^{k-1}/(k-1)^{|\mathcal B(m)|}\), which may still be exponentially large on the \(k^2\) scale.

The result demonstrates a concrete obstruction to uniform pointwise transfer. It says nothing about cancellations after summing over positive \(m\), and does not contradict the grouped-support interval bounds.
