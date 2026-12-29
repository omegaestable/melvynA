# Can a primorial-step progression survive a polynomial sieve?

All logarithms are natural. For each positive integer \(k\) set
\(H=\lfloor e^{3k}\rfloor\), \(Q=\prod_{p\le k,\ p\ {\rm prime}}p\).

Prove or refute the following assertion. There is a fixed \(\epsilon>0\)
such that for every sufficiently large \(k\) there are integers
\[
  H/4<n\le H/2,\qquad 1\le d\le H/(2k),\qquad Q\mid d,\qquad (n,d)=1
\]
for which **no** term \(n+id,\ 0\le i<k\), has a prime divisor at most
\(k^{1+\epsilon}\). Both \(n\) and \(d\) may depend on \(k\).

You may assume the following facts without proof. Write \(L=\log k\).
For every fixed \(\eta>0\) the conclusion holds with cutoff
\[
 z=k\exp(\sqrt{2L}+\gamma-1/3-\eta),
\]
where \(\gamma\) is Euler's constant. The target requires a fixed positive
exponent gain, however small.

Here is a precise limitation of one approach. Fix \(0<\epsilon<1\),
set \(z=k^{1+\epsilon}\), and take
\(G=\prod_{k<p\le z}\mathbb Z/p\mathbb Z\) over primes.
Let \(f(x)\) indicate that every coordinate \(x_p\) avoids
\(\{0,-1,\ldots,-(k-1)\}\) modulo \(p\). With uniform expectation on G,
\(\rho=\mathbb E_G f=\prod_{k<p\le z}(1-k/p)
=\exp(-(\log(1+\epsilon)+o(1))k)\).
Write \(\widehat T(\chi)=\mathbb E_G T\overline\chi\).
Every real \(T\) with \(T\le0\) wherever \(f=0\) and \(\mathbb E_G T>0\)
satisfies
\[
 \frac{\sum_\chi|\widehat T(\chi)|}{\mathbb E_G T}
 \ge \exp(\Omega_\epsilon(k\log k)).
\]
For any distribution on G supported on at most \(H^2\) points, the
largest nontrivial character bias is at least \((1-o(1))/H\).
Thus multiplying this maximum by the full Fourier norm cannot certify
positivity, even after optimizing T.

You may also use the following estimate for the actual pairs. Here allow
\(z=ke^U,\ \sqrt L\le U\le L\), with G, f and ρ defined at this z.
Put \(P=\prod_{k<p\le z}p\), \(R=H/(2kQ)\), and let r run over the primes
in \((R/2,R]\). Fix a nonnegative smooth weight w supported inside
\((1/4,1/2)\) with integral one. Set
\[
 \mathcal M(F)=\mathbb E_r H^{-1}\sum_{n\in\mathbb Z,\ (n,Qr)=1}
 w(n/H)F(n(Qr)^{-1}\bmod P).
\]
Here r is uniform, \(d=Qr\), and \(\mathcal M(1)\gg1/L\).
For \(\chi_c(x)=\exp(2\pi i cx/P)\), \(0<c<P\), one has
\[
 |\mathcal M(\chi_c)|\le e^{-2k+O(k/L)}
 \sum_{\ell\mid Q}\ell^{-1}\sum_{j\in\mathbb Z}
 \frac{\mathbf1_{Q/\ell\mid c+jP}}{1+j^2}.
\]
Let S be the entropy in natural units of the probability distribution
\(\nu(\chi)=|\widehat f(\chi)|^2/\rho\). There exists a real witness T
nonpositive off the good set, with uniform mean \((1+o(1))\rho\), satisfying
\[
 \sum_{\chi\ne1}|\widehat T(\chi)\mathcal M(\chi)|
 \le\rho\exp(S-2k-kU/(L+U)+O(k/L)).
\]
At \(U=\epsilon L\), \(S=2kL(\epsilon-\log(1+\epsilon))+O_\epsilon(k)\).
Thus the extra saving in the exponent is only of order k against a cost
of order \(k\log k\).

For clarity, the witness giving this bound is
\(T=(1-\sum_p X_p)|g|^2\), where \(X_p\) indicates the forbidden
coordinate and g retains the Fourier terms of f with
\(-\log\nu(\chi)\le S+k/L\) and at least
\(\lfloor\log Q/\log z\rfloor\) nonzero local labels in \((e^{-2}z,z]\).
For \(U\asymp\sqrt L\) the leading entropy is \(S\sim kU^2/L\).
Thus changing only the lower-order saving in the displayed estimate
cannot increase the leading coefficient beyond \(\sqrt2\).

Do not rederive these results. Prove the assertion for a fixed positive
exponent or refute it for every such exponent. Any method and any admissible
pairs are allowed. If unresolved, seek a bound addressing the order of the
loss, or a cutoff with \(U\ge(\sqrt2+c)\sqrt L\) for fixed \(c>0\).
Give the derivation and state the precise remaining gap.
