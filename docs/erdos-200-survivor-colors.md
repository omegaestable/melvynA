# Line colors at a hypothetical sifted survivor

**Status.** Pointwise, conditional observations, developed by the analytic
agent and checked non-blind by the structural agent. They have not had
two blind reviews and do not prove Erdős 200. They concern the labeled
expansions in [the bounded-color note](erdos-200-bounded-colors.md) and
[the growing-color note](erdos-200-growing-colors.md). They do not bound
signed contributions summed over nonsurvivors. The finite product
identities are checked exactly in `tests/test_erdos200.py`; that test does
not establish the asymptotic statement. No novelty or formal-verification
claim is made.

Fix \(\lambda>1\), let \(k\to\infty\), let \(J=J_k\ge2\), and put \(y=k^J\), \(\mathcal H=\{p:\lambda k<p\le y\}\). For each high prime use the joint density and local factors
\[
\rho_p=1-k/p+(k-1)/p^2,\quad
g_p=(f_p-\rho_p)/\rho_p,\quad
\rho_p g_p=-\sum_{i=0}^{k-1}L_{p,i}+(k-1)O_p,
\]
where \(L_{p,i}=\mathbf1_{p\mid n_i}-1/p\), \(O_p=\mathbf1_{p\mid a,m}-1/p^2\), and \(n_i=a+iQm\). Let \(\rho_H=\prod_{p\in\mathcal H}\rho_p\), and let \(f_L\) be the low-prime indicator.

At a full \(y\)-sifted survivor, \(f_L=1\), every centered line factor satisfies \(-L_{p,i}=1/p\), and every origin factor satisfies \(O_p=-1/p^2\). A **pure-line component** uses no origin factor, and its colors are its distinct term indices. All pure-line components are nonnegative at this point. Components containing origins can be signed.

## Exact indicator expansion

For the full indicator \(F=f_L\rho_H\prod_{p\in\mathcal H}(1+g_p)\), the total pure-line mass at a survivor, including empty high support, is
\[
A_L=\prod_{p\in\mathcal H}(\rho_p+k/p)
=\prod_{p\in\mathcal H}\left(1+\frac{k-1}{p^2}\right)
=1+O_\lambda(1/\log k). \tag{1}
\]
The total **absolute** mass of components with at least one origin is exactly
\[
A_O=\prod_{p\in\mathcal H}\left(1+\frac{2(k-1)}{p^2}\right)
-\prod_{p\in\mathcal H}\left(1+\frac{k-1}{p^2}\right)
=O_\lambda(1/\log k). \tag{2}
\]
Both estimates follow from \(k\sum_{p>\lambda k}p^{-2}=O_\lambda(1/\log k)\), uniformly in the upper endpoint. The signed origin-containing sum is \(1-A_L\), because the full indicator equals one.

## Product distribution on line colors

Normalize the positive pure-line weights by \(A_L\). For each high prime independently, choose no line or one of the \(k\) line colors, with weights \(\rho_p\) and \(1/p\) respectively. The probability of selecting any specified color at \(p\) is
\[
\zeta_p=\frac{1/p}{\rho_p+k/p}
=\frac1{p\rho_p+k}=\frac1{p+(k-1)/p}. \tag{3}
\]
Choices at a prime are mutually exclusive, while choices at distinct primes are independent. Thus
\[
\Pr(\text{a specified color is unused})
=\prod_{p\in\mathcal H}(1-\zeta_p)
=J^{-1}\bigl(1+O_\lambda(1/\log k)\bigr), \tag{4}
\]
uniformly in \(J\ge2\). Indeed, \(\zeta_p=1/p+O(k/p^3)\), \(\sum\zeta_p^2=O(1/(k\log k))\), and the reciprocal-prime estimate gives \(\sum_{\mathcal H}1/p=\log J+O_\lambda(1/\log k)\). By linearity, the expected number of unused colors is
\[
\mathbb E U=\frac{k}{J}\bigl(1+O_\lambda(1/\log k)\bigr). \tag{5}
\]
No independence between different colors is claimed. Markov's inequality implies that, for any threshold \(h>0\), the normalized pure-line mass with more than \(h\) unused colors is at most \(\mathbb E U/h\).

For the near-boundary choice \(t_k=\lfloor(\log k-2\log\log k)/C\rfloor\), \(\log J=C(t_k+1)\), one has \(J=\Theta(k/(\log k)^2)\). Hence \(\mathbb E U=O((\log k)^2)\), and pure-line mass \(1-o(1)\) uses at least \(k-\lceil(\log k)^3\rceil\) distinct colors. More generally, whenever \(J_k\to\infty\), Markov gives a proportion \(1-o(1)\) of pure-line mass on components using \((1-o(1))k\) colors.

## Square majorant: paired, unreduced expansion

There is a similar pointwise statement for the square majorant, but its labeling must be specified. Let
\[
P=f_L\rho_H\sum_{|S|\le r}\prod_{p\in S}g_p,\quad
W=P^2/(1-\varepsilon)^2,\quad
r=\lceil2e\,k(1+\log J)\rceil,\quad \varepsilon=2^{-r}.
\]
At the survivor, expand both copies of \(P\) using line and origin terms **before** replacing any \(g_p^2\) by a linear expression. A paired component may use the same prime in both copies; its colors are the union of line indices in the two copies. This paired labeling differs from the reduced \(g_p^2=a_p+b_pg_p\) labeling used in the bounded-color aggregate estimate.

Under the pure-line product distribution, the number of selected primes has mean \(\sum k\zeta_p\le k(1+\log J)\) eventually. Its tail above \(r\) is at most \(\varepsilon\) by the factorial-moment bound. Hence the truncated pure-line mass \(T_L\) in one copy satisfies
\[
A_L(1-\varepsilon)\le T_L\le A_L. \tag{6}
\]
The absolute mass of one-copy terms containing an origin is at most \(A_O\). Therefore the paired pure-line mass in \(W\) is \((T_L/(1-\varepsilon))^2=1+O_\lambda(1/\log k)\), and the absolute mass of paired components containing an origin in either copy is \(O_\lambda(1/\log k)\).

For the near-boundary choice, the normalized pure-line weights in either copy are the above product distribution conditioned on selecting at most \(r\) primes. A pair's color union contains all colors from its first copy, so (5), Markov, and (6) show that paired pure-line mass \(1-o(1)\) uses at least \(k-\lceil(\log k)^3\rceil\) colors. This is a statement about the paired, unreduced labeling only; it does not by itself control the reduced bounded-color expansion of \(W\).

## Scope

Every statement above is conditional on evaluating at a survivor; none asserts such a point exists. At nonsurvivors the line factors can change sign, and the pure-line masses are not probabilities. Pointwise concentration therefore does not bound their aggregate contribution over the triangle, does not imply \(F(0)=0\), and does not establish \(\sum W<1\).
