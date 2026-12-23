# Bounded line colors with unrestricted origin labels

**Status:** partial argument developed jointly by the analytic and structural
agents. The fixed-parameter candidate, SHA-256
`8e03413e328e2483edac24316de48cd17ad383f1ea4be4e25fcf65585b17b3dd`,
received two independent blind passes in audit `709eba6485c444c7`. Those
reviews concern the claims stated here, not Erdős 200 or the separately
derived growing-parameter extension. The result bounds a labeled subfamily
of an expanded joint square majorant; it is not a canonical Fourier-support
estimate. Exact finite tests of the local line and square identities are in
`tests/test_erdos200.py`.

Fix \(C,J>1\), \(\lambda>1\), and a fixed integer \(t\ge0\). Let \(N=\lfloor e^{Ck}\rfloor\), \(y=k^J\), \(Q=\prod_{p\le k}p\), \(H=\{p:\lambda k<p\le y\}\), \(B=\lfloor(N-2)/((k-1)Q)\rfloor\), and
\[
L_m=N-(k-1)Qm-1,\qquad X=\sum_{m\le B}L_m.
\]
The actual triangle is \(1\le m\le B\), \(2\le a\le N-(k-1)Qm\). Its local low-sieve indicator \(f_{\rm low}\) obeys \(0\le f_{\rm low}\le1\).

For \(p\in H\), let \(f_p\) indicate that none of the \(k\) terms \(a+iQm\), \(0\le i<k\), is divisible by \(p\), and put
\[
\rho_p=(1-1/p)(1-(k-1)/p),\quad
\beta_p=1-\rho_p,\quad g_p=(f_p-\rho_p)/\rho_p,\quad
\rho_H=\prod_{p\in H}\rho_p.
\]
Consider the joint square weight
\[
W=f_{\rm low}\frac{\rho_H^2}{(1-\varepsilon_k)^2}
\sum_{|S|,|T|\le r}g_Sg_T,\quad
g_S=\prod_{p\in S}g_p,
\]
where \(\varepsilon_k\to0\). Its majorant property is not used in this calculation.

## Claim and scope

Reduce each \(g_p^2\) to a constant plus a multiple of \(g_p\). In every remaining \(g_p\), choose a centered line label \(i\in\{0,\dots,k-1\}\) or a centered origin label, as below. Sum over all labeled terms with **at most \(t\) distinct line indices and arbitrarily many origin labels**. Take the absolute value of each such term's signed triangle sum, then add those absolute values. For fixed \(t\ge1\), the resulting quantity is
\[
O_{\lambda,J,t}\!\left(\rho_H k^t(X+BN^t)\right).
\tag{1}
\]
The line-free case \(t=0\) is \(O_{\lambda,J}(\rho_H(X+B^2))\). Hence, for \(t\ge1\), the bound is \(o(1)\) when \(\log J>(t+1)C-1\); for \(t=0\), it is \(o(1)\) when \(\log J>2C-1\).

This statement controls a representation-dependent labeled sum, with cancellation inside each labeled triangle sum before absolute values. It does not control all terms of the square, all components with many line indices, individual Fourier coefficients, or pointwise absolute mass.

## State and label expansion

Because \(f_p\) is an indicator,
\[
g_p^2=\alpha_p+\theta_p g_p,\quad
\alpha_p=\frac{1-\rho_p}{\rho_p},\quad
\theta_p=\frac{2(1-\rho_p)-1}{\rho_p}.
\]
After grouping by output support \(K\) and dropping the degree restrictions in the original square, the absolute coefficient is bounded by
\[
\prod_{p\notin K}(1+\alpha_p)\prod_{p\in K}(2+|\theta_p|).
\tag{2}
\]
At each prime outside \(K\), the two possibilities are neither occurrence or two occurrences producing \(\alpha_p\); at each prime in \(K\), they are one of two single occurrences or the double occurrence producing \(\theta_p\). This is an upper bound, so dropping truncation and any cancellations is permitted.

For \(p\in H\), put \(\ell_{i,p}=\mathbf1_{p\mid a+iQm}\) and \(o_p=\mathbf1_{p\mid a,\ p\mid m}\). The \(k\) forbidden lines meet only at the origin modulo \(p\), so
\[
g_p=\frac{-\sum_{i=0}^{k-1}(\ell_{i,p}-1/p)
 +(k-1)(o_p-1/p^2)}{\rho_p}.
\tag{3}
\]
For an output support \(K\), choose the disjoint sets \(O\subseteq K\) of origin labels and \(L=K\setminus O\) of line labels. Let \(q_O=\prod_{p\in O}p\), \(q_L=\prod_{p\in L}p\). For fixed \(t\ge1\), all line assignments using at most \(t\) distinct indices are covered by at most \(k^t t^{|L|}\) choices: select \(t\) ordered slots from the \(k\) possible indices, allowing repeats, then assign each line prime to a slot. This also overcounts safely when \(L=\varnothing\).

## Divisor-selection bound

Fix one labeled term, with \(j\le t\) actual line indices. Expand every centered factor by choosing the indicator or the constant. Let \(d_0\mid q_O\) be the product of active origin primes; let \(d_i\) be the product of active line primes assigned to index \(i\); and put \(d=d_0\prod_i d_i\). All these prime products are pairwise coprime. The absolute expansion coefficient before the \(\rho_p\) and \(k-1\) factors is
\[
\frac{d_0^2\prod_i d_i}{q_O^2q_L}=\frac{d_0d}{q_O^2q_L}.
\tag{4}
\]
On a contributing pair, \(d_0\mid a,m\), and \(d_i\mid a+iQm\). Since \(d_0\) divides every progression term, \(d_0d_i\mid a+iQm\le N\). If \(t\ge1\), assign any unused line slot to \(i=0\); multiplying over at most \(t\) slots gives \(d\le N^t\). This includes the case where no line divisor is active: then \(d=d_0\le a\le N\). If \(t=0\), \(d=d_0\le m\le B\). These statements also include \(d_0=1\) and the selection with no active divisors.

For each \(m\) divisible by \(d_0\), the active constraints determine one residue class for \(a\pmod d\), so there are at most \(L_m/d+1\) starts. Since \(L_m\) is nonnegative and decreasing,
\[
\sum_{\substack{m\le B\\d_0\mid m}}L_m\le X/d_0,
\qquad \#\{m\le B:d_0\mid m\}\le B/d_0.
\]
The first inequality holds by grouping each complete block of \(d_0\) consecutive rows: every row in a block is at least its final row. Thus the count is at most
\[
X/(d_0d)+B/d_0.
\]
Multiplying by (4) gives \((X+Bd)/(q_O^2q_L)\). Summing over active selections costs at most \(2^{|O|+|L|}\), and gives \((X+BN^t)2^{|K|}/(q_O^2q_L)\) for \(t\ge1\), or \((X+B^2)2^{|O|}/q_O^2\) for \(t=0\). The nonnegative low factor can be discarded at this stage: apply the triangle inequality to each selected indicator count and use \(f_{\rm low}\le1\).

## Euler-product summation

For \(t\ge1\), combine (2), (3), the divisor bound and the ordered-slot overcount. Since \(1+\alpha_p=1/\rho_p\), the total is at most
\[
\frac{\rho_H k^t(X+BN^t)}{(1-\varepsilon_k)^2}
\prod_{p\in H}\left(1+\frac{2t(2+|\theta_p|)}p
                      +\frac{2(k-1)(2+|\theta_p|)}{p^2}\right).
\tag{5}
\]
The two additions count, respectively, a line label and an origin label. Every prime gets at most one output label; the product safely sums all choices, including any number of origins. For \(p>\lambda k\), \(|\theta_p|=O_\lambda(1)\). Mertens and a dyadic prime-counting bound give
\[
\sum_{p\in H}\frac1p=O_J(1),\qquad
k\sum_{p\in H}\frac1{p^2}=O_\lambda(1/\log k).
\]
Thus the product in (5) is \(\exp(O_{\lambda,J}(t)+O_\lambda(1/\log k))\), proving (1) for fixed \(t\). For \(t=0\), the same argument with no line addition gives \(O(\rho_H(X+B^2))\), including the empty output support.

Finally, \(\log\rho_H=-(\log J+o(1))k\), \(X=\exp((2C-1+o(1))k)\), and \(B=\exp((C-1+o(1))k)\). The first statement follows by expanding the logarithm only for \(p>\lambda k\), where the error is \(O(k^2\sum p^{-2})=o(k)\). Also \(B^2=o(X)\). These estimates prove the thresholds in the claim.

## Remaining obligation

The rest of the labeled expansion has more than \(t\) distinct line indices. The terms in this note are not a separately defined canonical Fourier sector, and their complement may have cancellations with them. The bound by itself gives no estimate for that complement and no exclusion of even one rough survivor. The fixed-\(t\) threshold becomes stronger as \(t\) grows; this argument does not let \(t\to\infty\) with fixed \(C,J\).
