# Growing-dimensional sieve comparison: Lau 2026

## Source and exact scope

Cheuk Fung Lau, [*On the Number of Prime Factors of Consecutive Integers*, arXiv:2604.15042v3, 13 October 2026](https://arxiv.org/html/2604.15042v3), Theorem 1.1, states that there are an absolute \(C>0\) and infinitely many \(n\) such that \(\Omega(n+j)\le C\log j\) for every integer \(j\ge2\). This is an existence theorem for consecutive integers with few prime factors, not a theorem about all-prime arithmetic progressions or uniform exclusion at a specified prime endpoint. It is a recent preprint; we have checked its stated hypotheses and construction outline, not audited its proof.

In §2 and Proposition 5.2, the preprint uses \(K=\lfloor(\log x)^{1/1000}\rfloor\), \(w=0.15\log x\), and unequal levels \(R_j=x^{c/j^{50}}\) for \(j\le K\), with the required product-level budget \(\prod_{j\le K}R_j<x^\vartheta\) for fixed \(\vartheta<1\). It screens distinct shifts \(n+j\), averages over \(n\in[x,2x]\), and controls upper tails in a weighted probability measure. The theorem neither fixes a prime endpoint nor gives a signed sum of the dense Fourier conductors in the endpoint problem.

Proposition 5.1 and its union-bound deduction do give a conclusion at
the target length scale: for every fixed \(D>0\), taking \(x=e^{Dk}\)
produces, for large \(k\), an integer \(n\in[x,2x]\) such that all
\(n+2,\ldots,n+k+1\) have at most \(C_0\log(k+1)\) prime factors,
counted with multiplicity, for an absolute \(C_0\). This is a
common-difference-one progression at height \(e^{Dk+O(1)}\). It has
many composite terms and no relevant roughness guarantee, so it gives no
counterexample to the prime-progression assertion. The literature agent
identified this consequence; the host checked the proposition and its
quantifiers in the linked preprint.

## Local comparison in the endpoint problem

There is nevertheless a useful calculation suggested by the local comparison in Lau §2. Fix \(\lambda>1\), put \(K=k-1\), and let \(Y>\lambda k\). Uniformly in \(Y\),
\[
\exp\!\left(-O_\lambda\!\left(\frac{k}{\log k}\right)\right)
\le
\prod_{\lambda k<p\le Y}
\frac{1-K/p}{(1-1/p)^K}
\le1.\tag{1}
\]
Here the product is over primes. To prove (1), expand the logarithm at each prime:
\[
\log(1-K/p)-K\log(1-1/p)
=-\sum_{r\ge2}\frac{K^r-K}{r p^r}.
\]
For \(p>\lambda k\), this lies between \(-O_\lambda(K^2/p^2)\) and zero. The prime-counting bound \(\pi(t)\ll t/\log t\), applied to dyadic intervals, gives \(\sum_{p>\lambda k}p^{-2}\ll_\lambda1/(k\log k)\), establishing (1).

Thus, after deleting the primes at most \(\lambda k\), the dependence among the \(k-1\) individual local forbidden classes changes the Euler product by only \(e^{o(k)}\) relative to a product of one-form densities. This statement concerns the complete-period mean only. It does not control the incomplete positive interval or justify replacing its joint distribution by independent variables. Dropping the smaller sieve primes weakens any survivor-exclusion assertion, and no exclusion for the weakened sieve is proved here.

## Quantitative barrier to directly importing the construction

In the fixed-endpoint interval \(1\le m\le B\) with \(M\le e^{Ck}\), one has \(B\le e^{Ck}\). Thus any length \(x\) comparable to that interval satisfies \(\log x=O_C(k)\). For a product of individual sieve weights to screen all \(K=k-1\) forms beyond \(\lambda k\), each corresponding level must exceed \(\lambda k\); their product is then at least
\[
(\lambda k)^{k-1}=\exp((1+o(1))k\log k),
\]
which is larger than \(x^\vartheta=\exp(O_C(k))\) for every fixed \(\vartheta\). This violates the product-level condition in the cited construction. Unequal levels can respect the budget, but then no more than \(O_C(k/\log k)\) of them can exceed \(\lambda k\); an average over those selected positions does not by itself control the many-position complement.

**Concrete next test.** Seek an endpoint-specific, signed transfer theorem that retains the local factorization (1) while avoiding a product of one independent level per position, and bound its error on the positive \(m\)-interval uniformly in the prime endpoint. In the notation of the [session record](../docs/erdos-200-session-2026-12-23.md), this must control the dense large-conductor sum, not merely show that its full-period Euler factors nearly factorize. No such theorem is supplied by the cited source, and no unconditional claim about the missing bound follows here.
