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

One possible starting point is a smaller cutoff \(y=k\exp(b\sqrt{\log k})\),
where \(0<b<\sqrt2\). Here is a lead to verify if you use it. For
\(k<p\le y,\ p\nmid d\), put \(V_p=1_{p\mid\prod_{i=0}^{k-1}(n+id)}\),
\(\beta_p=k/p\), \(W=\sum V_p\), and \(w_p=\log(p/k)\). Form
\[
 F=\sum_A\prod_{p\in A}\frac{\beta_p-V_p}{1-\beta_p},\qquad
 Z=F|_{V_p=0\ \forall p}.
\]
Retain sets \(A\) of these primes with cardinality at most
\(\sum\beta_p+k^{2/3}\) and weight \(\sum_{p\in A}w_p\le\sum\beta_p w_p+k^{2/3}\).
The pointwise minorant is \((1-W)(F/Z)^2\). In the independent Bernoulli
model its expectation is asymptotic to \(\prod_p(1-\beta_p)\).
To transfer to the indicated interval, one can Fourier expand in \(n\),
then average the absolute error for each centered monomial over \(d\)
using a divisor bound. The weighted cutoff keeps the total absolute
coefficient bound to \(\exp((b^2+o(1))k)\).

At \(y=k^{1+\epsilon}\), however,
\(\sum\beta_p w_p\sim(\epsilon-\log(1+\epsilon))k\log k\). This estimate
on coefficients is too expensive. A signed estimate or a different
construction is needed. You may choose any method. Work on the assertion
itself. A translated interval, a complete period, or a failure of the
minorant does not settle it. A survivor need not consist of primes.

Give a self-contained proof or counterexample. If unresolved, give the
strongest justified partial result, its full derivation, one precise
remaining implication and one discriminating test, under the four headings
BEST, DERIVATION, GAP and TEST.
