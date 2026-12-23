# Endpoint support bands and a physical bad-prime range

**Status.** Candidate checked non-blind by the structural agent. Audit
`a19096fbd0464d5c` is **disputed**: one reviewer accepted the calculation
but returned uncertain, while the other alleged an arithmetic error in
the threshold. At \(b=Dk/\log\log k\) and \(\sigma^2\sim k\log k\),
the ratio \(\sigma/\sqrt b\) is asymptotic to
\(\sqrt{\log k\log\log k/D}\); its logarithm is of order
\(\tfrac12\log\log k\), not \(\tfrac12\log k\) as stated in that
objection. The disputed disposition is preserved. The final estimate is
restricted to a class of physical \(m\)'s; it is not an unrestricted
Fourier-sector bound and does not solve Erdős 200.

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

## A physical bad-count sector

Fix \(D>2(C-1)\). Choose an absolute \(a>0\) small enough that \(a<1/(4eK^2)\). For large \(k\), (4) makes \(b\mapsto b\log(\sigma/(K\sqrt b))\) increasing on \(1\le b\le ak\log k\). At \(b=Dk/\log\log k\), its value is \((D/2+o(1))k\), uniformly in \(m,M\). Hence, for every fixed contiguous support-size band \(0\le u\le v\),
\[
\sum_{\substack{1\le m\le B\\Dk/\log\log k\le b(m)\le ak\log k}}
\left|\sum_{s=u}^{v}H_{m,s}\right|=o(1),              \tag{6}
\]
uniformly in endpoints and the choice of \(u,v\), since \(B\le\exp((C-1+o(1))k)\). If the bad-count interval is empty, (6) is vacuous.

The restriction on \(m\) is a **physical** partition. Multiplication by its indicator mixes Fourier supports, so (6) is not an unrestricted global spectral-sector estimate. The ranges \(b<Dk/\log\log k\) and \(b>ak\log k\), especially a possible survivor \(b=0\), require separate analysis.
