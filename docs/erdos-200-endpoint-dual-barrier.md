# A periodic-majorant barrier for the fixed-endpoint sieve

**Status.** The analytic agent specialized an earlier dual-measure argument
to the fixed-endpoint sieve; the structural agent checked it non-blind.
Frozen candidate SHA-256
`d3aed2f18b00fdb2abab166c746d2bb395e43f61bb72ca8799e144060af3155e`
received two independent blind passes in `a73328e6c7ea41dd`. An exact
finite check of the measure's atoms and moments is in
`tests/test_erdos200.py`; it does not establish the asymptotic bound. The
argument concerns full-period means, not survivors on the actual initial
interval, and does not solve Erdős 200 or claim novelty.

Fix \(A>0\) and \(1/2<\theta<1\). Let \(k\ge3\), \(M\) be prime, \(y=M^\theta\ge2k\), and \(Q=\prod_{p\le k}p\). For each prime \(k<p\le y\), let
\[
E_p=\{M(jQ)^{-1}\bmod p:1\le j<k\}.
\]
Because \(p>k\) and \(p<M\), these are \(k-1\) distinct residues of density \(\rho_p=(k-1)/p\). For \(R\ge2\) put
\[
M_0=\operatorname{lcm}(1,\ldots,\lfloor R\rfloor)
\prod_{\substack{R<p\le y\\p\ \mathrm{prime}}}p,
\qquad
\mathcal S=\{m\bmod M_0:m\bmod p\notin E_p\text{ for all }k<p\le y\}.
\]
Every integer \(q\le R\) and every sieve prime divide \(M_0\).

**Claim.** If \(2\le R\le e^{Ak}\), then, for all large \(k\), uniformly in prime \(M\), a probability measure \(\mu\) on \(\mathbb Z/M_0\mathbb Z\) is uniform modulo every \(q\le R\) and satisfies
\[
\mu(\mathcal S)\ge\exp\!\left[-O_A\left(\frac{k\log\log k}{\log k}\right)\right]. \tag{1}
\]
Consequently, if \(W=\sum_{q\le R}W_q\), each \(W_q\) has period \(q\), the summands may be signed, and \(W\ge\mathbf1_{\mathcal S}\) everywhere, then its full-period mean satisfies the same lower bound. Constants do not depend on \(M\), \(y\), or the positions of the forbidden residues.

## Construction for arbitrary forbidden sets

Choose a finite set \(\mathcal P\) of sieve primes and \(s>0\). Under uniform independent CRT residues, the indicators \(X_p=\mathbf1_{E_p}\), \(p\in\mathcal P\), have product Bernoulli law \(\nu\) with means \(\rho_p\). Define
\[
t_p=p^{-s},\quad\rho'_p=(1-t_p)\rho_p,\quad
g_p(x)=\frac{\rho'_p-x}{1-\rho'_p},\quad
K(x)=\sum_{\substack{J\subseteq\mathcal P\\\prod_{p\in J}p\le R}}\prod_{p\in J}g_p(x_p),
\]
and let \(\nu'\) be the product Bernoulli law with means \(\rho'_p\). For every \(I\subseteq\mathcal P\) with \(\prod_{p\in I}p\le R\),
\[
\mathbb E_{\nu'}\!\left[K(X)\prod_{p\in I}X_p\right]
=\mathbf1_{\{I=\varnothing\}}.                       \tag{2}
\]
Indeed, \(\mathbb E_{\nu'}g_p=0\) and \(\mathbb E_{\nu'}[X_pg_p]=-\rho'_p\); only \(J\subseteq I\) survive, all such \(J\) occur, and their sum is \((\prod_{p\in I}\rho'_p)(1-1)^{|I|}\), equal to one for \(I=\varnothing\).

For included \(J\), \(1\le R^s\prod_{p\in J}t_p\), so
\[
|K(x)|\le R^s\prod_{p\in\mathcal P}(1+t_p|g_p(x_p)|). \tag{3}
\]
Multiplying by \(\nu'(x)/\nu(x)\), the local factor for \(x_p=1\) is \((1-t_p)(1+t_p)\le1\). At \(x_p=0\), it is at most \(\exp(2t_p\rho_p/(1-\rho_p))\). Consequently, if
\[
\delta=R^{-s}\exp\!\left(-2\sum_{p\in\mathcal P}p^{-s}\frac{\rho_p}{1-\rho_p}\right),
\]
then \(\delta\nu'(x)|K(x)|\le\nu(x)\) for every indicator vector. Define
\[
\widetilde\nu(x)=\nu(x)+\delta\bigl(\mathbf1_{\{x=0\}}-\nu'(x)K(x)\bigr). \tag{4}
\]
It is nonnegative; (2) at \(I=\varnothing\) shows it has mass one; and (2) for nonempty \(I\) shows that every mixed moment with \(\prod_{p\in I}p\le R\) agrees with \(\nu\). Moreover \(\widetilde\nu(0)\ge\delta\).

For any \(q\le R\), every subset of the selected primes dividing \(q\) has product at most \(q\). Preserved mixed moments determine their entire joint law. Conditional on the indicators, choose residues independently and uniformly within their indicated forbidden or allowed classes. Choose unselected residues independently and uniformly, and lift each residue uniformly to the prime power appearing in \(M_0\). CRT produces a measure \(\mu\) uniform modulo every \(q\le R\), including prime powers, and
\[
\mu(\mathcal S)\ge\prod_{\substack{k<p\le y\\p\notin\mathcal P}}(1-\rho_p)\,
R^{-s}\exp\!\left(-2\sum_{p\in\mathcal P}p^{-s}\frac{\rho_p}{1-\rho_p}\right). \tag{5}
\]

## Costs in the endpoint sieve

Take \(\mathcal P=\{p:2k<p\le y\}\) and \(s=\log\log k/\log k\). The unselected cost obeys
\[
\sum_{k<p\le2k}-\log(1-\rho_p)=O\!\left(\frac{k\log\log k}{\log k}\right). \tag{6}
\]
For (6), split at \(p-k=k/(\log k)^2\). Count all integers in the first range and sum \(\log(2k/(p-k+1))\); in the remaining range use \(O(k/\log k)\) primes and an \(O(\log\log k)\) bound for each term.

For \(p>2k\), \(\rho_p/(1-\rho_p)\le2k/p\). A dyadic use of \(\pi(x)\ll x/\log x\) gives
\[
\sum_{p>2k}p^{-s}\frac{\rho_p}{1-\rho_p}
\ll\frac{k(2k)^{-s}}{s\log(2k)}
=O\!\left(\frac{k}{\log k\log\log k}\right).       \tag{7}
\]
Also \(s\log R\le Ak\log\log k/\log k\). Equation (5) now proves (1). Each \(q\)-periodic summand has the same expectation under \(\mu\) as its full-period mean; hence \(\langle W\rangle=\mathbb E_\mu W\ge\mu(\mathcal S)\).

## Scope

If \(B=e^{\eta k+o(k)}\) for fixed \(\eta>0\), the formal main term \(B\langle W\rangle\) is exponentially large. The dual measure lives on the full CRT period; it neither produces a survivor in the actual interval nor excludes incomplete-period cancellation. It does not apply to constituent periods beyond \(e^{Ak}\), or to methods outside this global-period majorant class.
