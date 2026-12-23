# Bounded colors at a fixed prime endpoint

**Status:** candidate checked non-blind by a second agent; no concrete flaw found. It controls a labeled subfamily of the one-variable endpoint sieve, not its complement or Erdős 200. It has not received blind review or formal verification.

Fix \(C>1\), \(c_0>0\), \(\lambda>1\), \(1/2<\theta<1\), and a prime endpoint \(e^{c_0k}\le M\le e^{Ck}\). Put \(Q=\prod_{p\le k}p\), \(B=\lfloor(M-2)/((k-1)Q)\rfloor\), \(y=M^\theta\), and \(n_j(m)=M-jQm\), \(0\le j<k\), \(1\le m\le B\). If \(B=0\), there are no candidates. Prime progressions satisfy the lower endpoint bound for any fixed \(c_0<1\) and large \(k\).

For \(p\le k\), all terms are congruent to \(M\not\equiv0\pmod p\). For \(k<p\le y<M\), the endpoint is automatically nonzero, and the other terms vanish at the \(k-1\) distinct residues
\[
m\equiv M(jQ)^{-1}\pmod p,\qquad1\le j<k.           \tag{1}
\]
Let \(f_p(m)\) indicate that no term is divisible by \(p\), set \(\rho_p=1-(k-1)/p\), \(\mathcal H=\{p:\lambda k<p\le y\}\), \(\rho_H=\prod_{p\in\mathcal H}\rho_p\), and \(f_L=\prod_{k<p\le\lambda k}f_p\). Then
\[
F_M=f_L\rho_H\prod_{p\in\mathcal H}(1+g_p),\qquad
\rho_pg_p=-\sum_{j=1}^{k-1}\left(\mathbf1_{p\mid n_j}-\frac1p\right).
\tag{2}
\]
There is no origin term: \(p\mid m\) makes every term congruent to the nonzero \(M\pmod p\).

Write \(J_M=\theta\log M/\log k\), \(\ell_M=\log J_M\). Mertens and a uniform Taylor bound above \(\lambda k\) give, uniformly in (1),
\[
\ell_M=\log k-\log\log k+O_{C,c_0,\theta}(1),\qquad
\log\rho_H=-(k-1)\ell_M+O_\lambda(k/\log k).          \tag{3}
\]
The full one-variable CRT density, including primes \(k<p\le\lambda k\), has logarithm \(-k\log k+k\log\log k+O_{C,c_0,\theta}(k)\). Its period mean does not control the actual interval \(1\le m\le B\).

## Bounded line colors

Expand (2) into centered line factors and retain nonempty high-support labeled components using at most \(t\) distinct indices, \(1\le t\le k-1\). For a support \(S\), put \(q_S=\prod_{p\in S}p\). Expand centered factors over \(d\mid q_S\). Split \(d=\prod_jd_j\) by color. On a solution, each \(d_j\mid n_j\le M\), hence \(d\le M^t\). Since selected primes exceed \(k\), the congruences determine one residue \(m\bmod d\); there are at most \(B/d+1\) solutions. The weighted count is therefore at most \(B+M^t\). Drop \(f_L\le1\) only after taking absolute values.

At most \(k^t\) ordered palettes and \(t^{|S|}\) assignments cover all components; duplicates and unused entries only overcount. The \(2^{|S|}\) divisor choices yield
\[
\rho_H k^t(B+M^t)
\prod_{p\in\mathcal H}\left(1+\frac{2t}{p\rho_p}\right). \tag{6}
\]
Using \(B<M\), \(\rho_p\ge1-1/\lambda\), and (3), the logarithm of (6) is at most, uniformly in (1),
\[
(Ct-\ell_M)k+O_\lambda\!\left(\frac{k}{\log k}+t\ell_M+t\log k+1\right)+o(k).
\tag{7}
\]
The \(O_\lambda\) constant is independent of \(t,M\). If
\[
t=\left\lfloor\frac{\log k-\log\log k-\omega(k)}{C}\right\rfloor,
\quad\omega(k)\to\infty,\quad\omega(k)=o(\log k),      \tag{8}
\]
then (7) tends to \(-\infty\) uniformly. Choosing \(\omega=\log\log k\) gives an upper bound \(\exp(-(1+o(1))k\log\log k)\). The high-support-zero contribution is at most \(B\rho_H\), also negligible.

## Soft-product variant and scope

For the local soft product in [the soft-product note](erdos-200-soft-product-colors.md), \(q=\lceil(C+2)k/\log k\rceil\) suffices at a fixed endpoint. Since \(M\) is prime and \(p\le y<M\), its high local factor is
\[
h_p(m)^q=1-(1-\tau_p^q)\sum_{j=1}^{k-1}\mathbf1_{p\mid n_j},\qquad
\tau_p=\frac{k-1}{p^2+k-1}.
\]
Its centered line coefficients have magnitude at most one, and its local mean is at least \(\rho_p\). The argument through (7) holds with \(\rho_H\) replaced by the product of soft means, whose ratio to \(\rho_H\) is \(1+O(e^{-\Omega(k)})\) uniformly in \(y\). The total pointwise difference from \(F_M\) on the actual interval is at most \(e^{-3k+o(k)}\).

Only components with at most \(t\) colors are controlled; the soft product has unrestricted support. The interval sum is not shown to be less than one. Any endpoint argument must be uniform over each allowed prime \(M\), not merely averaged over endpoints.
