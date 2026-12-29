# Erdős 200 | What one exceptional start would have to do

**Open.** Let \(A(N)\) be the greatest length of an arithmetic progression
of primes at most \(N\) with positive integer step. Is \(A(N)=o(\log N)\)?
The elementary bound is \((1+o(1))\log N\). For a progression of length
\(t\) the first prime is at least \(t\) (otherwise its own index gives a
composite). Every prime below \(t\) divides the step. Apply the prime
number theorem to their product.

This note tests the [five questions](erdos-200-ledger.md). It uses the
[fixed-step square and entropy box](erdos-200-derivations.md) there,
including the earlier Astra and Sol contributions credited in the ledger.
The main reduction below concerns **both tails** of the square. Even
one start in the lower tail can still decide the problem.

## P23. A middle range that can be discarded and a large-hit obstruction

Fix \(C>1\), \(H=\lfloor e^{Ck}\rfloor\), \(Q=\prod_{p\le k}p\),
\(d>0,\ Q\mid d,\ (k-1)d\le H/2\). Let \(S_d\) be the integers
\(\sqrt H<n\le H-(k-1)d\) coprime to \(d\) for which all \(n+id\),
\(0\le i<k\), avoid primes through \(k^2\). Use primes
\(\mathcal P=\{k^2<p\le k^{2\exp(C+1)}:p\nmid d\}\).
Set \(r=\lfloor Ck\rfloor,\ \beta_p=k/(p-k)\).
A prime in \(\mathcal P\) hits if it divides any term. Let \(h=h(n)\)
be the number of hitting primes, and \(U\) the set of unhit primes in
\(\mathcal P\). Put
\[
 F=\sum_{j=0}^r [z^j](1-z)^h\prod_{p\in U}(1+\beta_p z),\qquad
 G=\sum_{j=0}^r [z^j]\prod_{p\in\mathcal P}(1+\beta_p z).
\]
This is exactly the P23 square's input, since a hit factor is \(-1\).
Write \(M=C+1,\ \delta=C\log(M/C),\ I(x)=M-x+x\log(x/M)\)
for \(x>0\), \(I(0)=M\). All bounds below are uniform in \(d\).

* For each fixed \(\epsilon>0\), the sum of \(F^2\) over starts in
  \(S_d\) with \(I(h/k)\le\delta-\epsilon\) is at most
  \(G^2\exp((-\epsilon+o(1))k)\).
* If **one** start in \(S_d\) has \(h\ge(4C+2+\epsilon)k\), then
  \(|F|>G\) there for all sufficiently large \(k\). This would violate
  P23, without giving an all-prime progression.

For example at \(C=3\) one can discard \(1.7k\le h\le6.9k\):
convexity bounds \(I\) there by \(0.86207\), below
\(3\log(4/3)>0.86304\). A count at least \((14+\epsilon)k\) would
already break the inequality.

**Proof.** Mertens' reciprocal prime estimate gives
\(\sum_{\mathcal P}\beta_p=(M+o(1))k\), since replacing \(\beta_p\)
by \(k/p\) costs \(O(k^2\sum_{j>k^2}j^{-2})=O(1)\), and only
\(O_C(k/\log k)\) eligible primes can divide \(d\).
Also \(\max\beta_p=O(1/k)\) and \(\sum\beta_p^2=O_C(1)\).
Writing \(T=\sum\beta_p\), the top coefficient of \(G\) lies between
\((T-r\max\beta_p)^r/r!\) and \(T^r/r!\) by ordered sampling.
The whole sum is at most \((r+1)T^r/r!\) eventually. Thus
\(\log G=(C+\delta+o(1))k\) by Stirling.

In the middle range \(h/k\) stays in a compact subset of \((0,\infty)\)
because \(\delta<M\). In particular \(h\ge1\). Summing coefficients
removes one factor of \(1-z\), so
\[
 F=[z^r](1-z)^{h-1}\prod_{p\in U}(1+\beta_p z).
\]
Use Cauchy's coefficient bound on \(|z|=\rho=\sqrt{C/M}<1\).
The log modulus of the product over \(U\) is \(Mk\Re z+o(k)\)
uniformly, by the square sum above and \(h\max\beta_p=O_C(1)\).
With \(x=|1-z|^2\) and \(\lambda=h/k\), twice the log of the bound,
divided by \(k\), is at most
\[
 -C\log(C/M)+M+C+\sup_{x>0}(\lambda\log x-Mx)+o(1)
 = C+\delta+I(\lambda)+o(1).
\]
The maximum is at \(x=\lambda/M\). There are at most \(H\) starts.
Dividing by \(G^2\) proves the first claim.

For the other direction put
\(D(z)=(1+z)^{h-1}\prod_{p\in U}(1-\beta_p z)=\sum_j a_j z^j\).
Then \(a_0=1,\ a_r=(-1)^rF\), and logarithmic differentiation gives
\[
 j a_j=(h-j)a_{j-1}
  -[z^{j-1}]D(z)(1+z)\sum_{p\in U}\frac{\beta_p}{1-\beta_p z}.
\]
Put \(B=M/C\). Suppose \(a_i\ge B a_{i-1}>0\) through \(i=j-1\).
The subtracted coefficient is at most
\[
 a_{j-1}(1+B^{-1})\sum_{p\in U}\frac{\beta_p}{1-\beta_p/B}
 \le a_{j-1}(M+C+o(1))k
\]
by bounding earlier coefficients by the geometric sequence, also valid
for \(j=1\). For \(j\le r\) the large-hit hypothesis therefore gives
\(j a_j\ge (M+\epsilon/2)k a_{j-1}\) eventually. This proves the
induction and \(a_r\ge ((M+\epsilon/2)k)^r/r!>G\) by the upper bound
on \(G\). No independence of divisibilities on the interval was used.

**Remaining test.** For the prescribed step
\(d=Q\,2^{\lfloor\log_2(H/(2kQ))\rfloor}\), bound the two tails on
this interval, or realize the large-hit obstruction. The case \(h=0\)
contributes \(G^2\) exactly. A proof of the full strict inequality for
every fixed \(C>1\) and every eligible \(d\) would settle the original
question. Indeed if little-o fails, take lengths \(t\ge c\log N\) with
last prime \(R\le N\) tending to infinity. Retain the last
\(k=\lfloor t/2\rfloor\) terms. On a subsequence \(\log R/k\to u\)
with \(2\le u\le 2/c\). Choose \(u<C<2u\). The retained terms lie
above \(R/2>\sqrt H\) and below \(H/2\). Their step is divisible by
\(Q\), and they give a coprime start with \(h=0\), since the polynomial
prime cutoff is eventually below \(\sqrt H\).

## P21. A one-digit test at a fixed thinning

Use \(L=\log k,\ V=\sqrt{2L}\) and primes \(ke^{V/2}<p\le ke^V\).
Write \(q_p=k/(3p)\), \(m_p=\lfloor p/(2k)\rfloor\),
\(b_p=\log(2m_p+1)\). Take independent uniform digits \(X_p\) on
\([-m_p,m_p]\cap\mathbb Z\), scaled by \(p^{-1}\bmod Q\).
For a fixed set \(E\), put \(f(E)=\mathcal H(\sum_{p\in E}X_p)\)
in nats, with sums modulo \(Q\). Select \(J_t\) independently with
probabilities \(tq_p\), \(0\le t\le1\), independently of the digits.
Let \(R_E\) be the support of the digit sum.

The desired bound \(\Pr(|R_{J_1}|\ge e^{ck})\ge\eta\) for some fixed
\(c,\eta>0\) eventually is equivalent to this test for **some fixed**
\(0<t<1\):
\[
 \sum_p q_p\,\mathbb E\left[f((J_t\setminus\{p\})\cup\{p\})
                     - f(J_t\setminus\{p\})\right]\gg k .
\]
Each difference for fixed other indices is the mutual information
between \(X_p\) and the sum including it. It is in \([0,b_p]\) and
decreases when more indices are included, by adding independent noise
and data processing. Thus \(g(t)=\mathbb E f(J_t)\) has nonincreasing
derivative equal to the display, by differentiating the finite product
measure and coupling the subsets by common uniform random variables.

The box bounds in the [derivations](erdos-200-derivations.md#1-from-random-boxes-to-entropy)
give \(\log |R_E|-|E|\log3\le f(E)\le\log|R_E|\),
\(\mathbb E|J_1|=o(k)\) and \(\sum q_p b_p\sim k/4\).
So the probability bound implies \(g(1)\gg k\).
Conversely \(f(J_1)\le\sum_{p\in J_1}b_p\) has second moment \(O(k^2)\)
by independence and \(\max b_p=O(\sqrt L)\). Cauchy–Schwarz above half
the mean gives the probability bound from \(g(1)\gg k\).
Finally \(g(1)\ge t g'(t)\) and \(g(1)\le t\sum q_p b_p+(1-t)g'(t)\).
Taking \(t\) sufficiently small proves the equivalence. No linear
lower bound for the displayed information has been obtained.

## P11 and P15. Which two intervals have to fail together?

Let \(X=(k-1)Q\) and fix \(1/2<\theta<1\). Consider an integer endpoint
\(M'\) coprime to \(Q\) with
\(\lfloor(M'-\lfloor(M')^\theta\rfloor-1)/X\rfloor=1\).
Then \(1<v=M'/X\le2+o(1)\), since \(M'\le2X+(M')^\theta\).
Use \(J_i=[0.15+0.1i,0.95+0.1i]X\) for \(0\le i\le10\), and add
the auxiliary \(J_{-1}=[0.05,0.85]X\). For \(1<v\le2.05\), take
\(j=\lfloor10(v-0.95)\rfloor\). Then \(0\le j\le11\).
If \(j=11\) use the pair \(9,10\). Otherwise use \(j-1,j\).
In either case both intervals lie in \([M'-X,M']\), by direct
comparison of endpoints. All integers there congruent to \(M'\bmod Q\)
are among \(M'-iQ,\ 0\le i<k\). Thus a P15 exception forces a
simultaneous miss on the indicated adjacent pair for one unit through
\(k^3\). The auxiliary interval matters at the left edge. A hit only
through \(k^8\) in P11 does not suffice for the P15 cutoff. Excluding
these paired misses at \(k^3\) would suffice, and is still open here.

## P20. The positive floor in the quartic

Keep the P20 hypotheses and the **unproved** upper bound
\(\exp(-(0.0447360+o(1))k)\) for its sum. For
\(P(h)=((h-9)^2(h-16)^2+1)/20737\) we have \(P(0)=1\) and
\(P(h)\ge1/20737\). If a retained start has at most
\(b=\lfloor0.013169k\rfloor\) hit positions, enlarge their set to
exactly \(b\) positions. Among \(m=\lfloor0.96k\rfloor\) chosen
positions take exactly \(j=\lfloor0.000023k\rfloor\) in this enlarged
set. The contribution is at least
\[
 \binom bj\binom{k-b}{m-j}\binom km^{-1}20737^{-j}.
\]
Writing \(a=0.013169,\ t=0.000023,\ H_2(x)=-x\log x-(1-x)\log(1-x)\),
its negative log per \(k\) tends by Stirling to
\[
 H_2(0.96)-aH_2(t/a)-(1-a)H_2((0.96-t)/(1-a))+t\log20737
 =0.0447343958\ldots < 0.0447360 .
\]
This would force more than \(0.013169k\) hit positions eventually.
The improvement is conditional. It supplies no bound on the quartic
sum on the actual screened interval.
