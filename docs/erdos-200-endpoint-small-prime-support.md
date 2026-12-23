# Fixed-endpoint Fourier groups supported on smaller primes

**Status:** candidate conditional on the classical complete Kloosterman
bound stated below. Audit `7b02161eb80f4674` is **disputed**: one report
passed, and the other objected to the product of the zero-frequency
densities at primes outside the support. The candidate defines exact
support with all those coordinates zero; a finite CRT check in
`tests/test_erdos200.py` verifies that their product is present in one
example. The conflicting verdict is preserved, not treated as a second
pass. The claim controls a specified family of supports, not the whole
interval discrepancy or Erdős 200.

Fix \(C>1\), \(1/2<\vartheta<1\), and \(0<\epsilon<1\). Let \(M>k\) be prime, \(M\le e^{Ck}\), and let \(y=M^\vartheta\), \(Q=\prod_{p\le k}p\), and
\[
B=\left\lfloor\frac{M-\lfloor y\rfloor-1}{(k-1)Q}\right\rfloor.
\]
If \(B<1\) the sum is empty. Otherwise \(\log M\ge(1-o(1))k\), so \(y\) eventually exceeds \(P_0=k^{2-\epsilon}\). For \(k<p\le y\), let \(f_p(m)\) indicate that none of \(M-jQm\), \(1\le j<k\), is divisible by \(p\). Its mean is \(\rho_p=1-(k-1)/p\), and
\[
F(m)=\prod_{k<p\le y}f_p(m),\quad
\Delta=\prod_{k<p\le y}\rho_p,\quad
\log\Delta=-k\log k+k\log\log k+O_{C,\vartheta}(k).
\tag{1}
\]
The roots are \(M(jQ)^{-1}\pmod p\), \(1\le j<k\), all distinct and nonzero. For (1), \(\log M\asymp_{C}k\) and Mertens yield \(\sum_{k<p\le y}1/p=\log k-\log\log k+O_{C,\vartheta}(1)\). The logarithmic cost in \((k,2k]\) is \(O(k)\), by replacing the prime factors with all integer factors; above \(2k\) the quadratic Taylor error is \(O(k/\log k)\).

**Claim.** Fix \(\alpha>0\) with
\[
\alpha<\frac{1}{2-3\epsilon/2}.
\tag{2}
\]
The aggregate interval contribution of all **nonempty exact supports** \(S\subseteq\{p:k<p\le P_0\}\) with \(|S|\le\lfloor\alpha k\rfloor\) is at most
\[
\exp\!\left(-[1-\alpha(2-3\epsilon/2)+o(1)]k\log k\right)=o(1),
\tag{3}
\]
uniformly in the allowed prime endpoints. Here an exact support means that the local Fourier coordinate is nonzero precisely for primes in \(S\); all coordinates at **every other sieve prime**, including primes above \(P_0\), are zero.

## Classical input and local coefficients

Use as an external classical input Weil's prime-field Kloosterman bound
\[
\left|\sum_{x\in\mathbf F_p^\times}e_p(ax+b/x)\right|\le2\sqrt p
\quad(b\ne0),
\]
with \(e_p(x)=e^{2\pi ix/p}\). A research source discussing classical Kloosterman sums and Weil's bound is [Kowalski and Sawin](https://arxiv.org/abs/1410.7892). Additive completion of an interval, whose Fourier transform has \(\ell^1\)-norm \(O(p\log p)\), gives uniformly for nonzero \(b\) and \(1\le L<p\),
\[
\left|\sum_{j=1}^{L}e_p(b/j)\right|\ll\sqrt p\log p.
\tag{4}
\]
Indeed, complete the interval sum by additive characters. Every completed sum is a Kloosterman sum as in the input; the zero additive frequency is harmless. The interval Fourier \(\ell^1\)-bound follows from the geometric-series estimate \(\min(L,p/(2|h|))\) for least nonzero residues \(|h|\le p/2\).

For \(u\not\equiv0\pmod p\), the local Fourier coefficient is
\[
\widehat f_p(u)=-\frac1p\sum_{j=1}^{k-1}
 e_p\!\left(-\frac{uM}{jQ}\right),
\quad
|\widehat f_p(u)|\le\frac{\min\{k-1,C_0\sqrt p\log p\}}p.
\tag{5}
\]
The coefficient's sign in the exponential is immaterial for the bound. Here \(M,Q,u\) are units modulo \(p\), so (4) applies.

## Interval and exact-support bound

For all positive integers \(q,B\), with \(D_B(v/q)=\sum_{m=1}^B e^{2\pi i mv/q}\),
\[
\sum_{v=1}^{q-1}|D_B(v/q)|\ll q(1+\log B).
\tag{6}
\]
For \(1\le v\le q/2\), the geometric sum is at most \(\min(B,q/(2v))\); pair \(v\) with \(q-v\). If \(B\le q\), split the harmonic sum at \(v=q/B\). If \(B>q\), the direct harmonic bound is \(O(q\log q)\le O(q\log B)\). The left side is zero for \(q=1\).

For nonempty \(S\) put \(q_S=\prod_{p\in S}p\), and let \(E(S)\) be the sum over \(1\le m\le B\) of all Fourier terms of exact support \(S\). The CRT identifies their global nonzero frequencies with primitive fractions \(v/q_S\). Using (5), then enlarging the primitive-frequency sum to all nonzero residues in (6),
\[
|E(S)|\ll(1+\log B)\Delta
 \prod_{p\in S}\frac{\min\{k-1,C_0\sqrt p\log p\}}{\rho_p}.
\tag{7}
\]
The \(q_S\) from (6) cancels the product of local denominators \(p\). The interval sum is grouped over all frequencies with this exact support before absolute values are taken across supports.

## Summing the selected supports

Write
\[
A_k=\sum_{k<p\le P_0}
 \frac{\min\{k-1,C_0\sqrt p\log p\}}{\rho_p}.
\]
For \(k<p\le2k\), write \(p=k+h\); then \(\rho_p=(h+1)/(k+h)\). Bounding by all integers \(1\le h\le k\) gives
\[
\sum_{k<p\le2k}\frac{C_0\sqrt p\log p}{\rho_p}
\ll \sqrt k\log k\sum_{h=1}^k\frac{k+h}{h+1}
\ll k^{3/2}\log^2 k.
\tag{8}
\]
For \(2k<p\le P_0\), \(\rho_p\ge1/2\), so even counting all integers gives
\[
\sum_{2k<p\le P_0}\frac{C_0\sqrt p\log p}{\rho_p}
\ll P_0^{3/2}\log P_0
\ll k^{3-3\epsilon/2}\log k.
\]
For every fixed \(0<\epsilon<1\), the exponent \(3-3\epsilon/2\) is strictly greater than \(3/2\); thus (8), even with its extra logarithm, is absorbed into
\[
A_k\le k^{3-3\epsilon/2+o(1)}.
\tag{9}
\]
The elementary symmetric-sum bound yields, for \(t=\lfloor\alpha k\rfloor\),
\[
\sum_{1\le|S|\le t}\prod_{p\in S}
\frac{\min\{k-1,C_0\sqrt p\log p\}}{\rho_p}
\le(t+1)\left(\frac{e\,k^{3-3\epsilon/2+o(1)}}{t}\right)^t
=\exp\!\left((\alpha(2-3\epsilon/2)+o(1))k\log k\right).
\]
Here the displayed upper bound on \(A_k\) is much larger than \(t\) for fixed \(\epsilon<1\), so the standard monotonicity of \((eA/s)^s\) on the relevant range applies. Equations (1) and (7) give (3); \(\log(1+\log B)=O(\log k)\) uniformly.

## Scope

The strict inequality in (2) is needed for a decaying bound. Supports with even one nonzero coordinate at a prime above \(k^{2-\epsilon}\), and larger supports entirely inside the band, remain unestimated. The result uses cancellation among the frequencies **within each exact support** but does not estimate the whole signed discrepancy. It is conditional on the cited classical complete-sum input and has not received independent blind review.
