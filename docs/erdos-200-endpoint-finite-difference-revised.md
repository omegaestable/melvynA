# Endpoint support bands: revised physical bad-prime range

**Status.** Revised candidate, separate from the earlier version. Audit
`450354549a9a44ce` is **disputed**: both reports checked the partial
calculation and found no genuine error, but both returned uncertain
verdicts. One report questioned the phrase “integral at most the
supremum”; the displayed integral is normalized by \(1/(2\pi)\), so this
inequality follows directly from integrating over an interval of length
\(2\pi\). The disposition remains disputed, not two passes. The estimate
concerns a physical bad-prime class, not an unrestricted Fourier-sector
bound, and does not solve Erdős 200.

Fix \(C>1\), \(c_0>0\), \(1/2<\theta<1\), and a prime endpoint \(e^{c_0k}\le M\le e^{Ck}\). Let \(y=M^\theta\), \(Q=\prod_{p\le k}p\), and \(1\le m\le B\), where \(B\le M/((k-1)Q)\) and the terms \(M-jQm\), \(0\le j<k\), are at least two. For \(k<p\le y\), let \(f_p(m)\) indicate that no term is divisible by \(p\), and put
\[
\beta_p=(k-1)/p,\quad\rho_p=1-\beta_p,\quad
\Delta=\prod_{k<p\le y}\rho_p,\quad
h_S(m)=\Delta\prod_{p\in S}\frac{f_p(m)-\rho_p}{\rho_p}.
\]
These are the exact-support Fourier projections, and \(\sum_Sh_S(m)=\prod_pf_p(m)\). Let \(\mathcal B(m)=\{p:f_p(m)=0\}\), \(b=|\mathcal B(m)|\), and
\[
H_m(z)=\sum_{s\ge0}H_{m,s}z^s,\qquad H_{m,s}=\sum_{|S|=s}h_S(m).
\]

## Exact generating identity

For every \(m\),
\[
H_m(z)=(1-z)^b\prod_{p\in\mathcal B(m)}\rho_p
        \prod_{p\notin\mathcal B(m)}(\rho_p+\beta_pz). \tag{1}
\]
Thus \(H_m(1)=0\) at a nonsurvivor. For \(b\ge1\), let \(Y\) be the sum of independent Bernoulli variables with means \(\beta_p\) over the good primes, and \(G(z)=\mathbb Ez^Y\). For fixed integer band endpoints \(0\le u\le v\),
\[
\sum_{s=u}^v H_{m,s}=
\left(\prod_{p\in\mathcal B(m)}\rho_p\right)
\left([z^v]-[z^{u-1}]\right)(1-z)^{b-1}G(z),          \tag{2}
\]
where a negative-index coefficient is zero. This follows by multiplying (1) by \((1-z)^{-1}\) as a formal power series.

## Good-prime variance for all actual points

Uniform Mertens and a prime-counting bound give
\[
\sum_p\beta_p=k\log k-k\log\log k+O_{C,c_0,\theta}(k),\qquad
\sum_p\beta_p^2=O(k/\log k).                          \tag{3}
\]
Uniformly over **all** actual \(m\), \(\sum_{p\in\mathcal B(m)}\beta_p=O_C(k)\). For \(k<p\le k^2\), the sum over all such primes is at most \(k(\log2+o(1))\). Every bad \(p>k^2\) divides \(\prod_{j=1}^{k-1}(M-jQm)\le M^{k-1}\); there are \(O_C(k^2/\log k)\) such distinct primes, each with \(\beta_p\le1/k\). Their contribution is \(O_C(k/\log k)\). Hence the good-prime variance satisfies
\[
\sigma^2=\sum_{p\notin\mathcal B(m)}\beta_p\rho_p
=(1+o(1))k\log k                                     \tag{4}
\]
uniformly for every actual \(m\) and every endpoint in the stated range.

## Fourier-Gaussian bound

The characteristic function obeys
\(|G(e^{it})|\le\exp(-2\sigma^2\sin^2(t/2))\). Fourier inversion therefore gives, for \(b\ge1\),
\[
\left|[z^v](1-z)^{b-1}G(z)\right|
\le\frac1{2\pi}\int_{-\pi}^{\pi}|1-e^{it}|^{b-1}
e^{-2\sigma^2\sin^2(t/2)}\,dt
\le\left(\frac{K\sqrt b}{\sigma}\right)^b            \tag{5}
\]
with an absolute \(K\ge1\). For the last inequality, use \(|1-e^{it}|\le|t|\), \(|\sin(t/2)|\ge|t|/\pi\) on \([-\pi,\pi]\), and bound the Gaussian moment \(\sigma^{-b}\Gamma(b/2)\) by \((K\sqrt b/\sigma)^b\).

For every fixed \(b\), (2)–(5) bound any fixed contiguous cardinality band pointwise by \(O_b((k\log k)^{-b/2})\). That polynomial bound alone cannot be summed over exponentially many \(m\).

## A sharper physical bad-count sector

For \(b\ge2\), the integral in (5) has the sharper bound
\[
\left|[z^v](1-z)^{b-1}G(z)\right|
\le\left(\frac{b-1}{e\sigma^2}\right)^{(b-1)/2}
\quad\text{whenever }b-1\le4\sigma^2.                 \tag{6}
\]
Indeed, put \(x=\sin^2(t/2)\in[0,1]\). The integral is at most the supremum of \((4x)^{(b-1)/2}e^{-2\sigma^2x}\), attained at \(x=(b-1)/(4\sigma^2)\) under the stated condition.

Fix \(D>2(C-1)\) and **any** fixed \(0<a<e\). Let \(b_- = \lceil Dk/\log\log k\rceil\) and \(b_+=\lfloor ak\log k\rfloor\). Uniform (4) provides a deterministic lower bound \(\sigma_*^2=(1-o(1))k\log k\) valid for every actual \(m\). For large \(k\), \(b_+-1\le4\sigma_*^2\), so (6) applies throughout the integer range \(b_-\le b\le b_+\). The exponent
\[
f(x)=\frac{x}{2}\log\frac{e\sigma_*^2}{x},\qquad x=b-1,
\]
is concave. Its minimum on \([b_--1,b_+-1]\) occurs at an endpoint. At the lower endpoint, \(\log(e\sigma_*^2/(b_--1))=\log\log k+\log\log\log k+O(1)\), so the value is \((D/2+o(1))k\). At the upper endpoint it is \((a/2)\log(e/a)\,k\log k+o(k\log k)\), which is positive and larger. Thus (2), (6), and \(B\le\exp((C-1+o(1))k)\) imply, for every fixed contiguous support-size band \(0\le u\le v\),
\[
\sum_{\substack{1\le m\le B\\Dk/\log\log k\le b(m)\le ak\log k}}
\left|\sum_{s=u}^{v}H_{m,s}\right|=o(1).              \tag{7}
\]
The bound is uniform in endpoints and the choice of \(u,v\). If the bad-count interval is empty, (7) is vacuous.

The restriction on \(m\) is a **physical** partition. Multiplication by its indicator mixes Fourier supports, so (7) is not an unrestricted global spectral-sector estimate. The ranges \(b<Dk/\log\log k\) and \(b>ak\log k\), especially a possible survivor \(b=0\), require separate analysis.
