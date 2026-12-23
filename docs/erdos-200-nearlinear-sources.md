# Source check: the near-linear endpoint candidate

This checks the external finite-field input used in (3) of [the candidate](../docs/erdos-200-endpoint-nearlinear.md). It does **not** audit the repeated differencing, product averaging, polynomial brackets, or the candidate theorem as a whole.

## Complete reciprocal sum

Todd Cochrane and Christopher Pinner, [*Using Stepanov's method for exponential sums involving rational functions*](https://www.math.ksu.edu/~cochrane/research/stepmix.pdf), Theorem 1.1 and equations (1.5)–(1.12); published in *Journal of Number Theory* **116** (2006), 270–292, [DOI 10.1016/j.jnt.2005.04.001](https://doi.org/10.1016/j.jnt.2005.04.001). The linked authors' copy has a later date; the theorem and notation were also checked against the journal-version text.

Take a prime \(p\), distinct \(s_i\in\mathbb F_p\), and nonzero \(a_i\in\mathbb F_p\), \(1\le i\le h\), and set
\[
F(X)=\sum_{i=1}^h\frac{a_i}{X+s_i}.
\]
Every pole is simple with nonzero residue, so it is genuinely present. In the source's notation, take its multiplicative function \(g\equiv1\), polynomial part degree parameter \(M=0\), and denominator factors \(f_i=X+s_i\) of degrees \(D_i=1\) and multiplicities \(e_i=1\). Its parameter \(L=\sum_i(e_i+1)D_i\) is therefore \(2h\). Condition (1.12), requiring pole orders not divisible by the characteristic, holds for every \(p\). Its discussion before Theorem 1.1 explains that such a pole precludes the Artin–Schreier degeneration \(F=H^p-H+c\).

Theorem 1.1 implies, for a nontrivial additive character \(e_p\),
\[
\left|\sum_{x\in\mathbb F_p\setminus\{-s_1,\dots,-s_h\}}
e_p(F(x))\right|\le(2h-1)\sqrt p.\tag{1}
\]
The dependence is explicitly linear in \(h\), with no implicit constant depending on \(h\); only distinctness of the poles limits \(h\le p\). This is the complete-sum input needed by the candidate.

## From (1) to the candidate's local correlation

Let \(I\) be the indicator of a nonzero dilation of the interval \(\{1,\ldots,k-1\}\bmod p\), for \(p>k\). With the normalized finite Fourier transform, \(\widehat I(0)=(k-1)/p=\beta\), and
\[
\sum_{r\ne0}|\widehat I(r)|\ll\log p
\]
with an absolute constant: dilation merely permutes frequencies, and the interval geometric sum gives the bound. Define \(x^{-1}=0\) at \(x=0\). Since \(I(0)=0\), for all \(x\in\mathbb F_p\), including \(x=0\),
\[
I(x^{-1})-\beta=\sum_{r\ne0}\widehat I(r)e_p(r x^{-1}).
\]
This is the centered function \(f_p\) in the candidate. Expand the product over \(h\) distinct shifts. Each choice of nonzero frequencies produces the reciprocal phase in (1). In the actual product, the \(h\) pole positions have inverse defined as zero; for each Fourier phase those positions contribute at most \(h\) in absolute value. Hence, for an absolute \(K\),
\[
\left|\frac1p\sum_{x\bmod p}\prod_{i=1}^h f_p(x+s_i)\right|
\le\frac{(2h-1)\sqrt p+h}{p}
\left(\sum_{r\ne0}|\widehat I(r)|\right)^h
\le h(K\log p)^h p^{-1/2}.\tag{2}
\]
The absolute constant \(K\) absorbs the displayed numerical factor. The bound is uniform in the endpoint dilation, the coefficients, the field, and the distinct shifts. In particular, for \(p\ge k\) and \(h\le(\log k)^{1-\epsilon}\), the right side is at most \(p^{-1/3}\) for all sufficiently large \(k\), for fixed \(\epsilon>0\).

## What nearby short-interval results state

Ayla Gafni and Terence Tao, [*Rough numbers between consecutive primes*, arXiv:2508.06463v1](https://arxiv.org/html/2508.06463v1), Lemmas 2.1 and 3.1, take fixed \(0<\beta<\alpha<1\), \(H=\lfloor(\log X)^\alpha\rfloor\), and \(z=\exp((\log X)^\beta)\). Their higher-moment lemma bounds the \(K\)-th centered moment of the number of ordinary \(z\)-rough integers in \((x,x+H]\), averaged over \(x\in[X,2X]\), by \(H^{K/2+o(1)}\), with **fixed** natural \(K\) and implied constants allowed to depend on \(K\). This is not a pointwise bound in \(x\), and its random variable is an ordinary one-dimensional rough count, not the product of the endpoint's \(k-1\) inverse-residue conditions.

Lau's recent [growing-dimensional construction](https://arxiv.org/html/2604.15042v3) uses \(K=(\log x)^{1/1000}\) and a product-level constraint; see [the quantitative comparison](erdos-200-lau-growing-dimension.md). Neither source proves the candidate's uniform short-interval transfer (4). No matching existing theorem was found in this focused search; that is a search outcome, not a claim of nonexistence.
