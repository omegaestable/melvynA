# A fixed-prime progression bound and its uniformity barrier

Andrea Freschi, Robert Hancock and Andrew Treglown, [*Typical Ramsey properties of the primes, abelian groups and other discrete structures*, arXiv:2405.19113v2](https://arxiv.org/html/2405.19113v2), Lemma 2.3, state: for fixed \(k\ge2\), a chosen position \(\ell\in[k]\), and every prime \(q\le n\), the number of \(k\)-term progressions of primes at most \(n\) whose \(\ell\)-th term is \(q\) is
\[
O_k\left(\frac n{(\log n)^{k-1}}\right).
\]
The paper writes \(O\) without a subscript in the lemma. Its §10.1 and Appendix A.1 make the dependence on \(k\) explicit: the underlying sieve dimension and cutoff parameter are fixed in advance, and constants and the sufficiently-large threshold depend on them. The estimate is uniform in the chosen prime \(q\) and position for fixed \(k\); it is not stated uniformly for \(k\asymp\log n\).

The proof also bounds progressions containing a prime \(p'\le\sqrt n\) other than \(q\) by at most \(k\pi(\sqrt n)\), which is \(o(n/(\log n)^{k-1})\) for fixed \(k\). At \(n=e^{Ck}\), that numerical bound is vastly larger than \(n/(\log n)^{k-1}\). Thus this proof step too cannot be carried over unchanged to growing \(k\).

## The explicit sieve main term at growing dimension

Their Appendix A.1 invokes [Tao, *254A, Notes 4*, Theorem 32](https://terrytao.wordpress.com/2015/01/21/254a-notes-4-some-sieve-theory/): with **fixed** sieve dimension \(t\), fixed cutoff \(C_0\), and local excluded class counts \(\omega(p)=t\) for \(p\ge C_0\), the sifted interval is bounded by
\[
(2^t t!+\varepsilon)\,\mathfrak S\,\frac n{(\log n)^t}
\]
once \(n\) is sufficiently large depending on \(t,C_0,\varepsilon\), where
\[
\mathfrak S=\prod_p(1-1/p)^{-t}(1-\omega(p)/p).
\]
The source does not say this estimate is valid in a uniform growing-dimensional range. Even hypothetically granting it in the range of interest, its displayed upper bound is numerically too large for exclusion.

To see this, take \(t=k-1\), \(\omega(p)=0\) for \(p<k\), and \(\omega(p)=k-1\) for \(p\ge k\), precisely the local dimensions of the paper's sieve before its separate handling of the prime \(q\). Mertens' theorem gives
\[
\log\prod_{p<k}(1-1/p)^{-(k-1)}
=(k-1)\log\log k+O(k).
\]
The logarithm of each factor at \(p\ge k\) is nonpositive. The total absolute loss for \(k\le p\le2k\) is \(O(k)\): ignoring primality and putting \(r=p-k+1\), it is bounded by \(\sum_{r=1}^{k+1}\log(2k/r)=O(k)\), with the positive normalization term omitted. For \(p>2k\), Taylor expansion and the prime harmonic-square estimate give \(O(k/\log k)\). Therefore
\[
\log\mathfrak S=(k-1)\log\log k+O(k).\tag{1}
\]
For fixed \(C>0\), putting \(n=e^{Ck}\) into the leading expression and using Stirling gives
\[
\log\left(2^{k-1}(k-1)!\,\mathfrak S\,
\frac n{(\log n)^{k-1}}\right)
=Ck+k\log\log k+O_C(k).
\]
This is larger than \(\log n=Ck\) for sufficiently large \(k\). It is a diagnosis of this displayed sieve majorant, not a lower bound on the actual number of prime progressions.

## A direct obstruction to arbitrary-class uniformization

For every even \(k\ge4\), and for every prime \(p\ge k\), choose \(k-1\) distinct forbidden classes modulo \(p\) that avoid both 0 and 1. This is possible because \(p\ge k+1\) and hence \(p-2\ge k-1\). Then both 0 and 1 avoid every local set, so the positive interval \([1,n]\) always contains a survivor. Thus an arbitrary-class analogue of the endpoint sieve cannot exclude all positive points, even if the known zero survivor and all local class counts are preserved. This does not construct the special inverse-residue classes coming from a common prime endpoint \(M\), and does not contradict Erdős 200.

The substantive missing ingredient is dependence across primes arising from the common endpoint and interval, or another argument that excludes the special configurations. A smaller fixed-\(k\) implied constant, a full-period density calculation, or an estimate for arbitrary local classes is not sufficient by itself.
