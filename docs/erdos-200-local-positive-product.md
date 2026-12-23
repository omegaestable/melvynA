# A globally nonnegative local product

**Status:** partial construction developed by the host and analytic agent,
then checked non-blind by the structural agent. The frozen candidate,
SHA-256 `77486b573282ff706974644b5ba1f071ebc1380a378e406417b21a2531d5fe35`,
received two independent blind passes in audit `008c1e64fb1349bf`. The exact local values and fixed-row means have finite checks in
`tests/test_erdos200.py`. This produces a globally nonnegative periodic
majorant extremely close to the rough-sieve indicator on the actual
triangle; it does not bound the survivor count or solve Erdős 200.

Fix \(C>1\), \(\lambda>1\), and \(y=k^J\), either with fixed \(J>1\) or with \(\log y=o(k)\) and \(y>\lambda k\). Let \(N=\lfloor e^{Ck}\rfloor\), \(Q=\prod_{p\le k}p\), \(H=\{p:\lambda k<p\le y\}\), \(M=\prod_{p\le y}p\), and let \(f_{\rm low}\) be the indicator that all terms \(n_i=a+iQm\), \(0\le i<k\), avoid primes at most \(\lambda k\).

For \(p\in H\), set
\[
\rho_p=1-\frac kp+\frac{k-1}{p^2},\quad
z_p=\frac{k-1}{p^2},\quad
o_p=\mathbf1_{p\mid a,\,p\mid m},\quad
h_p(a,m)=\frac{(1-o_p)(\rho_p+k/p-\sum_{i=0}^{k-1}\mathbf1_{p\mid n_i})}{1+z_p}.
\]
Because \(p>k\) and \(p\nmid Q\), the forbidden lines intersect only at the origin. At the origin \(h_p=0\); at any other point, \(h_p=1\) if the local condition is good and
\[
h_p=\gamma_p:=\frac{z_p}{1+z_p}<\frac{1}{\lambda^2 k}
\]
if exactly one line is bad. Thus for any integer \(q\ge1\), with \(F\) the complete \(y\)-sieve indicator,
\[
V_q(a,m)=f_{\rm low}(a,m)\prod_{p\in H}h_p(a,m)^q,
\qquad 0\le F\le V_q\le1.
\tag{1}
\]
The equality \(V_q=F=1\) holds at every survivor. The product is periodic modulo \(M\) in each coordinate and is nonnegative even at nonprimitive origin points.

## Pointwise closeness on the actual triangle

Choose \(q=\lceil(2C+2)k/\log k\rceil\). At an actual nonsurvivor either \(f_{\rm low}=0\), giving \(V_q=0\), or at least one high factor is at most \(1/(\lambda^2 k)\). Therefore
\[
0\le\sum_{\rm triangle}(V_q-F)
\le X\left(\frac{1}{\lambda^2 k}\right)^q
\le\exp(-3k+o(k)),
\tag{2}
\]
where \(X=\exp((2C-1+o(1))k)\) is the number of triangle points. In particular the triangle sum of \(V_q\) is the **unknown survivor count plus an exponentially small correction**. Equation (2) does not bound that count.

## Exact period means

At fixed \(m\), write \(\rho_{m,p}=1-1/p\) if \(p\mid m\), and \(\rho_{m,p}=1-k/p\) otherwise; put \(c_m=\prod_{p\le y}\rho_{m,p}\), with the usual low-prime densities. CRT gives the exact fixed-row mean
\[
\mathbb E_{a\bmod M}V_q(a,m)
=c_m\prod_{\substack{p\in H\\p\nmid m}}
 \left(1+\frac{k}{p-k}\gamma_p^q\right).
\tag{3}
\]
Indeed, if \(p\mid m\), the origin residue in \(a\) contributes zero and all other residues contribute one; otherwise there are \(k\) bad residues, each contributing \(\gamma_p^q\).

For fixed \(J\), or the stated subexponential cutoffs,
\[
\sum_{p\in H}\frac{k}{p-k}=O_\lambda(k(1+\log J)),\qquad
\log(k(1+\log J))=o(k).
\]
Thus (3) is uniformly
\[
\mathbb E_a V_q(a,m)=c_m\left(1+O\!\left(\exp(-(2C+2)k+o(k))\right)\right).
\tag{4}
\]
The error is nonnegative; the expression gives an upper bound, not a matching asymptotic for it.

For completeness, the exact **joint** period mean over \((a,m)\bmod M\) is
\[
\left(\prod_{p\le k}(1-1/p)\right)
\left(\prod_{k<p\le\lambda k}\rho_p\right)
\prod_{p\in H}\left(\rho_p+\frac{k(p-1)}{p^2}\gamma_p^q\right).
\tag{5}
\]
At a high prime there is one origin pair, \(k(p-1)\) pairs on exactly one forbidden line, and the remaining \(p^2\rho_p\) pairs are good. The low joint densities are \(1-1/p\) for \(p\le k\) and \(\rho_p\) thereafter. These formulas are consequences of CRT, not triangle estimates.

## Comparison and missing step

On primitive pairs \((a,m)=1\), \(V_q\) is the \(q\)th power of the earlier pure-line product after dividing each high factor by \(1+z_p\). The origin multiplier makes (1) nonnegative for all pairs. The product in (1) has no bounded high-support guarantee, unlike the truncated square: in fact, at each fixed \(m\), every nonzero local \(a\)-Fourier coefficient of \(h_p^q\) is nonzero. If \(p\mid m\), it is the coefficient of \(\mathbf1_{a\ne0}\). Otherwise \(h_p^q=\gamma_p^q+(1-\gamma_p^q)f_p\), and the nonzero Fourier coefficients of \(f_p\) are nonvanishing geometric sums over \(k<p\) distinct roots. Hence every subset of high primes occurs as a fixed-row high \(a\)-support. This is not a lower bound on their summed amplitudes.

The large-truncation square recorded separately has bounded high support and a smaller \(e^{-\Omega(k^2)}\) triangle correction, but likewise leaves its signed discrepancy uncontrolled. Neither small period means nor the closeness in (2) provide an estimate of the actual survivor count.
