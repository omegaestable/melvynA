# The primorial-step and \(B=1\) endpoint subcases

This is a focused source search, not a claim that the literature search is exhaustive. No checked source found here excludes all sufficiently large instances of the subcase below.

Fix \(1/2<\theta<1\), let \(Q=\prod_{p\le k}p\), \(D=(k-1)Q\), \(M\) prime, and
\[
B=\left\lfloor\frac{M-\lfloor M^\theta\rfloor-1}{D}\right\rfloor.
\]
If \(B=1\), the only allowed positive difference parameter is \(m=1\), so the sole candidate progression is \(M,M-Q,\ldots,M-(k-1)Q\). Moreover,
\[
D+\lfloor M^\theta\rfloor+1\le M\le2D+\lfloor M^\theta\rfloor.
\]
Since \(\theta<1\), this forces \(M/D\in[1+o(1),2+o(1)]\), and the prime number theorem gives \(\log M=(1+o(1))k\). The condition \(m=1\) by itself is broader: it also occurs when \(B>1\), and does not force this near-minimal height.

An exact small example shows that the \(B=1\) case is not identically empty. For \(k=10\), \(Q=210\), \(M=2089\), and \(\theta=3/5\), one has \(\lfloor M^\theta\rfloor=98\), \(B=1\), and
\[
199,409,619,829,1039,1249,1459,1669,1879,2089
\]
are all prime. All ten exceed the cutoff 98. Thus any exclusion must be asymptotic. This is an explicitly checkable finite witness, not evidence for or against an asymptotic claim.

## Relevant primary sources

* Freschi, Hancock and Treglown, [Lemma 2.3](https://web.mat.bham.ac.uk/A.Treglown/typicalramsey.pdf), bound the number of prime \(k\)-term progressions through a specified prime and position by \(O_k(n/\log^{k-1}n)\) for fixed \(k\), uniformly in the specified prime \(q\le n\). Their §10.1 and Appendix A.1 derive this from a fixed-dimensional sieve; the \(k\)-dependent threshold and constants are decisive, and the displayed proof's small-prime error also loses control when \(k\asymp\log n\). See [the quantitative source audit](erdos-200-fixed-prime-literature.md). It does not prove the present subcase.

* Ford, Green, Konyagin and Tao, [*Large gaps between consecutive prime numbers*, §2 and Lemma 2.4](https://www.ford126.web.illinois.edu/wwwpapers/primegaps.pdf), study prime progressions with step \(r!p\), with \(p\) a prime in a dyadic interval. They explicitly fix \(r\), permit \(o(1)\) to depend on \(r\), and obtain asymptotic counts for suitable almost-all sets of primes and starting points; a footnote observes that the primorial \(P(r)\) could replace \(r!\). This is not a theorem for fixed step exactly \(P(r)\): the extra variable \(p\) is averaged, \(r\) is fixed, and the almost-all qualification allows exceptions. In particular it supplies no growing-\(k\), single-endpoint \(B=1\) exclusion.

* Green and Tao, [*The primes contain arbitrarily long arithmetic progressions*, Theorem 1.1](https://people.maths.ox.ac.uk/~tillmann/GreenTao.pdf), give infinitely many prime progressions for each fixed length. The common differences are not asserted equal to the least primorial step. Their [quantitative follow-up](https://people.maths.ox.ac.uk/greenbj/papers/back-of-an-envelope.pdf) gives a seven-exponential-tower height upper bound for the first progression of a given length, with no fixed-primorial-step claim. These are existence results and do not give a lower bound beyond the elementary primorial obstruction.

* Tao's [Theorem 32 on sieving an interval](https://terrytao.wordpress.com/2015/01/21/254a-notes-4-some-sieve-theory/) assumes its dimension fixed and includes the factor \(2^k k!\) and a singular series. The source requires the interval length sufficiently large in terms of the dimension. For the actual local dimension near \(k\) and heights \(e^{Ck}\), even its formal main term is far above one; its fixed-dimension proof cannot be substituted for the missing estimate.

No argument above proves a nontrivial lower bound for the first all-prime tuple with step \(Q\) in the required simultaneous regime. A concrete remaining task is to bound, for the single coefficient \(m=1\), the number of starting values in the moving window \(M\asymp kQ\) that survive every prime up to \(M^\theta\), using the special common primorial step rather than a fixed-\(k\) sieve constant.
