# Growing the bounded-color range

**Status.** Candidate extension of [the bounded-color note](erdos-200-bounded-colors.md). Audit `016f2eb5ea36409d` is **disputed**: both reports accepted the partial estimates in their detailed discussion, but one rated the candidate a gap because the explicitly excluded many-color complement remains uncontrolled, and the other rated it uncertain. This is not recorded as two blind passes. The estimates have no formal verification or novelty assessment, and do not solve Erdős 200.

Fix \(C>1\), \(\lambda>1\), and let \(k\to\infty\). Write \(\ell_k=\log J_k\), \(y_k=k^{J_k}\), and \(t_k\) for a nonnegative integer. Use the triangle, joint sieve indicator, square majorant, and labeled line/origin expansion of the bounded-color note, with \(J\) replaced by \(J_k\). Let \(\mathcal H_k=\{p:\lambda k<p\le y_k\}\),
\[
\rho_p=1-\frac{k}{p}+\frac{k-1}{p^2},\qquad
\rho_H=\prod_{p\in\mathcal H_k}\rho_p.
\]
All components below have nonempty high support. A line color is a distinct term index; any number of centered-origin factors is permitted.

## Uniform estimates and growing cutoff

Assume \(J_k\ge2\) eventually. The reciprocal-prime estimate, uniformly in the upper endpoint, gives
\[
\sum_{\lambda k<p\le y_k}\frac1p
=\log\log y_k-\log\log(\lambda k)+O_\lambda(1/\log k)
=\ell_k+O_\lambda(1/\log k).                         \tag{1}
\]
The prime-counting bound gives
\[
k^2\sum_{p>\lambda k}\frac1{p^2}=O_\lambda(k/\log k),\qquad
k\sum_{p>\lambda k}\frac1{p^2}=O_\lambda(1/\log k). \tag{2}
\]
Since \(1-\rho_p\le k/p\le1/\lambda\), Taylor expansion is uniform on this high-prime range. Equations (1)–(2) imply
\[
\log\rho_H=-k\ell_k+O_\lambda(k/\log k).             \tag{3}
\]
The joint high-prime Bernoulli mean is
\(\mu_k=\sum_{p\in\mathcal H_k}(1-\rho_p)=k\ell_k+O_\lambda(k/\log k)\).
Choose
\[
r_k=\left\lceil2e\,k(1+\ell_k)\right\rceil.          \tag{4}
\]
For all sufficiently large \(k\), \(\mu_k\le k(1+\ell_k)\), and the factorial-moment bound gives
\[
\Pr(X>r_k)\le(e\mu_k/(r_k+1))^{r_k+1}\le 2^{-r_k}.
\tag{5}
\]
Thus the same truncated-square construction, with \(\varepsilon_k=2^{-r_k}\), is a pointwise majorant and has normalizing factor \((1-\varepsilon_k)^{-2}=1+o(1)\). Its high-prime support has size at most \(2r_k=O(k(1+\ell_k))\). The divisor estimates below do not use this support cutoff: they drop the truncation before taking an upper bound.

## A general bound

The divisor argument of the bounded-color note remains valid for \(t_k\) colors, including arbitrary origin factors. It bounds the sum of absolute values of the individual labeled component contributions, for both the indicator and the square majorant, by
\[
\exp\!\left(
\bigl[(t_k+1)C-1-\ell_k\bigr]k
 +O_\lambda\!\left(\frac{k}{\log k}+t_k\ell_k+t_k\log k+1\right)
 +o(k)\right),                                        \tag{6}
\]
when \(t_k\ge1\) and \(t_k\le k\). The \(O_\lambda\) constant is independent of \(t_k\) and \(J_k\). The bound is an upper bound, not an asymptotic equality. The \(o(k)\) comes from \(\theta(k)=k+o(k)\); the floor error in \(\log N\) is negligible after multiplication by \(t_k\) in the examples below.

For completeness, the origin/line divisor expansion gives the factor \(X+BN^{t_k}\). If \(d_0\) is the selected origin divisor and \(d_j\) are selected line divisors, then on a solution \(d_0d_j\mid n_{i_j}\le N\). Thus the combined modulus \(d=d_0\prod_jd_j\le N^{t_k}\). Monotonicity of the triangle slice lengths gives weighted count \(d_0d\,T\le X+Bd\). For no line colors, the separate bound \(X+B^2=O(X)\) applies. The \(k^{t_k}\) palette choices contribute \(t_k\log k\). The local state and origin factors give a product bounded by \(\exp(O_\lambda(t_k\ell_k+1/\log k))\), using (1)–(2); in the square expansion the factor \(\rho_H^{-1}\) from the state product cancels one of the two prefactors \(\rho_H\). Duplicate palettes and unused entries only overcount the absolute sum.

Consequently, if
\[
\Delta_k:=\ell_k-[(t_k+1)C-1]>0,\qquad
\frac{k}{\log k}+t_k\ell_k+t_k\log k=o(k\Delta_k), \tag{7}
\]
and the displayed PNT and floor errors are also \(o(k\Delta_k)\), then the aggregate contribution of all nonempty high-support components using at most \(t_k\) line colors is \(o(1)\). This is a labeled algebraic grouping, not a disjoint global Fourier partition.

## Three explicit choices

1. Take \(t_k=\lfloor\sqrt{\log k}\rfloor\) and \(\ell_k=(C+1)t_k\). Then
   \(\log y_k=e^{(C+1)t_k}\log k=k^{o(1)}=o(k)\),
   \(\Delta_k=t_k-C+1\to\infty\), and the overhead in (6) is \(o(kt_k)\). The controlled aggregate is \(\exp(-(1+o(1))kt_k)\) **as an upper bound**; no matching lower bound is asserted.
2. More strongly, fix \(0<\alpha<1/C\) and \(C\alpha<a<1\), and take
   \(t_k=\lfloor\alpha\log k\rfloor\), \(\ell_k=a\log k\). Then
   \(J_k=k^a\), \(\log y_k=k^a\log k=o(k)\), and (6) bounds the controlled aggregate by
   \[
   \exp\bigl(-(a-C\alpha+o(1))k\log k\bigr).         \tag{8}
   \]
   Thus this method reaches any fixed coefficient \(\alpha<1/C\) of \(\log k\). The condition \(\log y_k=o(k)\) forces \(\ell_k\le\log k-\log\log k-\omega(1)\); within the sufficient condition \(\ell_k>Ct_k+O(1)\), the leading coefficient \(1/C\) is a limiting boundary of this estimate, not a barrier theorem for other methods.
3. A near-boundary choice, proposed by the structural agent, is
   \(t_k=\lfloor(\log k-2\log\log k)/C\rfloor\) and \(\ell_k=C(t_k+1)\). Then \(t_k=(1/C-o(1))\log k\), \(J_k=O(k/(\log k)^2)\), and \(\log y_k=O(k/\log k)=o(k)\). Here \(\Delta_k=1\), while the overhead in (6) is \(o(k)\); the controlled aggregate is at most \(\exp(-k+o(k))\).

## Relation to the prime question and remaining obstacle

For a prime progression of length \(k+1\), every prime \(q\le(k+1)/2\) divides its difference \(d\): otherwise its \(k+1\) terms contain at least two multiples of \(q\), and both would have to equal \(q\). The product of those primes is \(\exp((1/2+o(1))k)>k+1\), so \(d>k+1\). If a prime \(p\le k\) did not divide \(d\), a term would equal \(p\); it would have to be the first term, since all later terms exceed \(p\). But the term at index \(p\) exists and is a larger multiple of \(p\), a contradiction. Hence \(d\ge\prod_{p\le k}p=\exp((1+o(1))k)\). Dropping the first term gives a length-\(k\) progression whose first term exceeds \(y_k\) whenever \(\log y_k=o(k)\), so every retained prime is \(y_k\)-rough. If the original endpoint is at most \(e^{C_0(k+1)}\), choose any fixed \(C>C_0\) to absorb the one-term shift for all large \(k\).

Thus this growing-cutoff setup is relevant to the exact target, but (6) controls only components with at most \(t_k\) distinct line colors. The remaining high-support components can use more colors and may carry the whole survivor signal. Neither \(F(0)=0\) nor \(\sum W<1\) follows.
