# Fixed-prime-endpoint one-variable reduction

**Status:** partial candidate; the signed interval discrepancy below is
unproved, and this is not a solution of Erdős 200. Audit
`7d7c4af9d5c24ed5` is **disputed**: one report passed the stated partial
claims, while the other rated them a gap because the explicitly unproved
discrepancy remains open, even though it found no incorrect inequality in
the displayed reduction. The additional zero-difference observation at
the end was not part of that frozen candidate. Fix 1/2<theta<1 and C>1. For prime M>k put y=M^theta, Q=prod_{p<=k}p, H=(k-1)Q, and B=floor((M-floor(y)-1)/H). If B<1 the interval is empty. Otherwise, for 1<=m<=B, set n_j=M-jQm, 0<=j<k. These are exactly the k-term progressions ending at M, with difference Qm and first term greater than y.

All p<=k are automatically avoided: n_j=M mod p and M>k is prime. For k<p<=y<M, the j=0 term is M and is not divisible by p. For 1<=j<k the unique bad residue is m=M(jQ)^(-1) mod p. These k-1 residues are distinct and nonzero. Hence the exact one-variable CRT period P=prod_{k<p<=y}p has good density

Delta=prod_{k<p<=y}(1-(k-1)/p).  (1)

Each pair is primitive: gcd(M-Hm,m)=gcd(M,m)=1 since m<M and M is prime. The terms are pairwise coprime as well: a common divisor divides (j-i)Qm, is coprime to Qm, and every prime divisor of |j-i|<k divides Q.

Uniformly over prime M<=exp(Ck) with B>=1, M>H implies log M>=(1-o(1))k, and B<=exp((C-1+o(1))k). Mertens gives sum_{k<p<=y}1/p=log k-loglog k+O_{C,theta}(1), and consequently

log Delta=-k log k+k loglog k+O_{C,theta}(k).  (2)

For (2), the interval p>2k has quadratic Taylor error O(k/log k). In (k,2k] a crude O(k) logarithmic cost follows by replacing primes with all integers. The Taylor estimate is not uniform down to p=k+1.

## Positive one-variable soft product

Let f_p(m) indicate avoidance of the k-1 roots at p. Put z_p=(k-1)/p², gamma_p=z_p/(1+z_p), q=ceil((C+2)k/log k), and

F(m)=prod_{k<p<=y}f_p(m),
V(m)=prod_{k<p<=y}[f_p(m)+gamma_p^q(1-f_p(m))].  (3)

Then 0<=F<=V<=1, V=F=1 at survivors, and every nonsurvivor has V<=k^(-q). Therefore

0<=sum_{m=1}^B(V(m)-F(m))<=B k^(-q)<=exp(-3k+o(k)).  (4)

The exact period mean is

<V>=prod_{k<p<=y}[1-(k-1)/p+(k-1)gamma_p^q/p]
    =Delta(1+O(exp(-(C+2)k+o(k)))).  (5)

For the error, sum_{k<p<=y}(k-1)/(p-k+1)=O_C(k log k): bound p<=2k by an integer harmonic sum, and use Mertens above 2k. Thus B<V>=o(1). The missing signed endpoint discrepancy is E(M,k)=sum_{m<=B}V(m)-B<V>. A uniform upper bound E(M,k)<=1/2 would exclude survivors, but neither (4) nor (5) proves it. In fact (4) says sum V is the unknown integer survivor count plus a tiny correction.

## Equivalence and endpoint uniformity

The no-survivor assertion for every fixed C>1 is equivalent to Erdős 200. If F(m)=1, all terms exceed y>=sqrt M, hence are prime. Conversely, an endpoint M of a hypothetical long prime progression is prime. Delete its first term; the remaining length-k progression has difference divisible by Q, and its new first term exceeds M/k. The original difference is at least the primorial up to k, so M>=exp((1+o(1))k) and M^(1-theta)>k eventually. Thus the retained terms exceed M^theta. A strict enlargement of C absorbs the one-term shortening. The cutoff must follow the actual endpoint; a bound averaged over M is not enough.

## Method-specific scalar Selberg barrier

For the one-variable sieve, write nu_p=k-1 and, for R=exp(Ak) with fixed A>0, define the standard Selberg denominator

G(R)=sum_{d<=R, squarefree, p|d => k<p<=y} prod_{p|d} nu_p/(p-nu_p).

Then G(R)=exp(o(k)) uniformly in M<=exp(Ck). Indeed, take s=loglog k/log k. Rankin's bound and log(1+x)<=x give

log G(R)<=s log R + sum_{k<p<=y} [(k-1)/(p-k+1)]p^(-s).

The first term is O_A(k loglog k/log k). For k<p<=2k, dyadic Brun-Titchmarsh shells give sum k/(p-k+1)=O(k loglog k); multiplying by k^(-s)=1/log k yields o(k). For p>2k, partial summation and pi(x)<<x/log x give sum p^(-1-s)<< (2k)^(-s)/(s log k), hence the weighted tail is o(k). The term d=1 gives G(R)>=1.

For completeness, the standard optimized scalar Selberg square has period mean 1/G(R). Write g(p)=nu_p/p, extend g multiplicatively to squarefree divisors, and define h(q)=prod_{p|q}(1/g(p)-1). For weights lambda_d supported on d<=R with lambda_1=1, CRT gives the square's period mean sum_{d,e}lambda_d lambda_e g([d,e]). Since g([d,e])=g(d)g(e) sum_{q|gcd(d,e)}h(q), this mean is sum_q h(q)Y_q², where Y_q=sum_{d:q|d}lambda_d g(d). Reverse Mobius inversion gives sum_q mu(q)Y_q=1. Cauchy–Schwarz gives mean >=1/sum_q mu²(q)/h(q)=1/G(R); equality is attained by Y_q=mu(q)/(G(R)h(q)), inverted back to lambda_d. All sums are finite and supported on squarefree divisors of P.

Thus for exponentially long intervals B=exp((C-1+o(1))k), C>1, its ideal main term B/G(R) remains exp((C-1-o(1))k), too large by itself to exclude one survivor. This is a barrier to that standard square and its usual main-term/absolute-error route, not a lower bound on the actual survivor count or a general impossibility theorem.

## The zero-difference obstruction to uniform shifts

The literature agent observed that every local forbidden residue is
nonzero, so the full periodic sieve has \(F(0)=1\). This point corresponds
to zero common difference and is excluded from the actual interval
\([1,B]\). If \(B\ge1\), the translated interval \([-B+1,0]\) contains
that point, while its period-mean prediction is \(B\Delta=o(1)\). Therefore
no bound making the signed discrepancy uniformly smaller than, say,
\(1/2\) over all translates of length \(B\) can hold. The required
estimate must use the distinguished interval of positive differences.
This is an exact obstruction to a uniform-shift approach, not a
counterexample to the original prime question.

The analytic and structural agents also checked a pointwise description of
the signal at zero. Write \(\beta_p=(k-1)/p\), \(\rho_p=1-\beta_p\).
The Fourier projection with exact prime support \(S\), evaluated at zero,
is \(\Delta\prod_{p\in S}\beta_p/\rho_p\). These nonnegative quantities
form the probability distribution of an independent Bernoulli support with
parameters \(\beta_p\), whose mean is
\(k\log k-k\log\log k+O_{C,\theta}(k)\). Chernoff's inequality gives
mass \(e^{-(1+o(1))k\log k}\) on supports of size at most \(Lk\), for
every fixed \(L>0\). Thus almost all of the zero-difference signal is in
supports larger than every fixed multiple of \(k\). This diagnostic has
only non-blind checks and makes no assertion about the positive interval.
More precisely, its variance is \((1+o(1))k\log k\), and the usual
Bernoulli Chernoff bound puts \(1-e^{-\Omega_\varepsilon(k\log k)}\) of
that pointwise mass on supports with size between
\((1-\varepsilon)k\log k\) and \((1+\varepsilon)k\log k\), for any fixed
\(\varepsilon>0\). The exact location of this dense shell does not by
itself control its signed contribution at positive differences.
The same support distribution gives a sharper conductor diagnostic. If
\(q_S=\prod_{p\in S}p\), then
\[
\mathbb E\log q_S=(1+o(1))k\log y,\qquad
\operatorname{Var}(\log q_S)=O(k(\log y)^2).
\]
Here \(\log y=\Theta(k)\). The first estimate follows from
\(\sum_{p\le x}(\log p)/p=\log x+O(1)\); the second follows by partial
summation. Chebyshev therefore puts \(1-O_\varepsilon(1/k)\) of the
zero-difference mass on conductors in
\([e^{(1-\varepsilon)k\log y},e^{(1+\varepsilon)k\log y}]\).
These are typically \(e^{\Theta(k^2)}\), much larger than the
near-reciprocal-density range. The calculation was checked non-blind and
does not bound the positive interval.

There is also a local absolute-value obstruction. Put \(K=k-1\), and let
\(A_p(u)=\sum_{j=1}^K e_p(uM(jQ)^{-1})\). Parseval gives
\(\sum_{u\ne0}|A_p(u)|^2=pK-K^2\), while \(|A_p(u)|\le K\). Therefore
\(\sum_{u\ne0}|A_p(u)|\ge p-K\), and the normalized local Fourier
\(\ell^1\) norm is at least \(2(1-K/p)\). For every \(p\ge4K\) it is at
least \(3/2\); all other local norms are at least one since \(f_p(0)=1\).
CRT makes the full product's \(\ell^1\) norm at least
\((3/2)^{\#\{p:4K\le p\le y\}}\). This lower bound, observed by the
literature agent, shows that discarding all Fourier signs creates a very
large coefficient sum. It does not lower-bound the interval discrepancy,
whose kernel weights and signs may cancel.

At the opposite end, all singleton exact supports are negligible on the
actual interval, including primes larger than \(B\). Indeed, for a fixed
\(p\), their combined contribution is
\[
\frac{\Delta}{\rho_p}\sum_{m=1}^B(f_p(m)-\rho_p).
\]
Each of the \(K\) forbidden residue classes has counting error at most
one, so the absolute value is at most \(\Delta K/\rho_p\). Since
\(\rho_p\ge1/p\) and \(y\le e^{\theta Ck}\), summing over \(p\le y\)
costs at most \(\Delta K y^2=o(1)\). Consequently the unresolved nonzero
contribution can be restricted to supports of size at least two and
conductor greater than \(B\). This elementary deduction and the Kimi
postdoc's separate calculation agree; the statement has not itself had
two blind reviews.
