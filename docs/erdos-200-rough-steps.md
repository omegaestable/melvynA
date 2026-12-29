# Rough progressions for almost every primorial multiple

**Erdős 200 remains open.** For integers \(N\ge2\), let \(L(N)\) be the
largest \(k\) for which \(a,a+d,\ldots,a+(k-1)d\) are all prime, where
\(a\ge2,\ d\ge1\) are integers and \(a+(k-1)d\le N\). The question is
whether \(L(N)=o(\log N)\). All logarithms are natural.

If \(a<k\), the term at index \(a\) is composite. Thus \(a\ge k\), so
each prime \(p<k\) divides \(d\), since otherwise one of the first \(p\)
terms is a multiple of \(p\) larger than \(p\). The prime number theorem
gives \(L(N)\le(1+o(1))\log N\). The following partial result tests
how much further one can get by just excluding small factors.

## Claim

Fix \(C>1\) and \(0<b<\sqrt{C-1}\). As the integer \(k\) tends to infinity, put
\[
 H=\lfloor e^{Ck}\rfloor,\quad Q=\prod_{p\le k}p,\quad
 L=\log k,\quad y=k\exp(b\sqrt L),\qquad J=(H/4,H/2]\cap\mathbb Z .
\]
Take \(d\) among the positive multiples of \(Q\) at most \(H/(2k)\).
There are \(\exp((C-1+o(1))k)\) such steps. Let \(S_d\) count \(n\in J\)
with \((n,d)=1\) such that all \(k\) terms \(n+id,\ 0\le i<k\), have no
prime divisor at most \(y\). Put
\[
 \mathcal P_d=\{p\text{ prime}:k<p\le y,\ p\nmid d\},\qquad
 \Delta_d=\prod_{p\in\mathcal P_d}(1-k/p).
\]
Outside at most \(\exp((b^2+o(1))k)\) exceptional steps, uniformly,
\[
 S_d=(1+o(1))\,|J|\,\frac{\varphi(d)}d\,\Delta_d,\qquad
 -\log\Delta_d=(b+o(1))k/\sqrt L.                                      \tag{1}
\]
Moreover, for each fixed \(b^2<\alpha<C-1\), outside at most
\(\exp(\alpha k)\) steps, at least half of these starts have **all terms
squarefree and at most \(O_{C,b,\alpha}(\log k)\) prime terms**. The terms
are pairwise coprime in every counted progression. Indeed a shared prime
would divide \(d\) or a nonzero index difference smaller than \(k\), hence
would divide both \(d\) and \(n\). All terms lie in \((H/4,H]\).

## Averaging a frequency over the steps

For \(p\in\mathcal P_d\) let \(V_p(n)\) indicate that some term is
divisible by \(p\), and set \(\beta_p=k/p,\ f_p=V_p-\beta_p\).
Write \(f_A=\prod_{p\in A}f_p\), including \(f_\varnothing=1\).
Fix \(0\le i<k\) and \(1\le q\le H\) with all its prime factors above
\(y\). For \(A\subseteq\{p:k<p\le y\}\) of size \(O(k/\sqrt L)\), we claim
\[
 \sum_{\substack{d\ {\rm as\ above}\\(d,q)=1,\ A\subseteq\mathcal P_d}}
 \frac1H\left|
 \sum_{\substack{n\in J,\ (n,d)=1\\q\mid n+id}} f_A(n)
 -\mathbf1_{A=\varnothing}\frac{|J|\varphi(d)}{dq}
 \right|\le \exp(o(k)).                                                \tag{2}
\]
The bound is uniform, with the constant in the size restriction fixed.
We use the elementary estimate \(\tau(m)=\exp(o(k))\) uniformly for
\(1\le m\le\exp(O(k\sqrt L))\). Primes at most \(\sqrt k\) contribute
\(O(\sqrt k\log(k\sqrt L))\) to \(\log\tau(m)\). Larger primes have
total multiplicity \(O(k/\sqrt L)\), and \(a+1\le2^a\) for each exponent.
For the empty set, inclusion-exclusion over divisors of \(d\) and CRT give
error at most \(\tau(d)\) before normalization, proving (2).

For nonempty \(A\), expand coprimality by Möbius inversion with \(l\mid d\).
Write \(d=ls\), \(n=lt\). The congruence is \(t=qv-is\) with \(v\) in an
integer interval. Modulo \(p\in A\), evaluate the centered indicator of
\(\{0,-1,\ldots,-(k-1)\}\) at \(qv s^{-1}-i\). Its constant Fourier
coefficient is zero. The nonzero normalized coefficients have absolute
sum \(O(\log p)\), since the coefficient at \(1\le h<p\) is bounded by
\(1/(2\min(h,p-h))\) by the geometric series. These coefficients are
independent of \(d,l\).

Fix the nonzero frequencies \(h_p\) and set
\[
 R=\prod_{p\in A}p,\quad U=\sum_{p\in A}h_p/p,\qquad
 \theta=\sum_{p\in A} h_p q(s^{-1}\bmod p)/p.
\]
Choose an integer \(m\) nearest to \(\theta\). Then
\(j=qU-s(\theta-m)\) is an integer with \(|j|\le H(|A|+1)\).
Moreover \(s\mid R(qU-j)\) since \(R\theta\) is integral. This integer
is nonzero, as reduction modulo any \(p\in A\) gives \(qh_pR/p\ne0\bmod p\).
Its absolute value has logarithm \(O(k\sqrt L)\).
The geometric sum over \(v\), divided by \(H\), is at most
\[
 O\left(\frac1l\min\left(1,\frac1{|qU-j|}\right)\right)
\]
by the trivial length bound \(O(H/l)\), the reciprocal distance bound
and \(s/H\le1/l\). For fixed \(l,j\), there are at most \(\exp(o(k))\)
choices of \(s\) by the divisor estimate. The displayed minimum sums to
\(O(\log(H(|A|+1)))\) over \(j\), and the sum of \(1/l\) is \(O(\log H)\).
Finally the product of Fourier coefficient norms is
\(\exp(O(|A|\log L))=\exp(o(k))\). This proves (2), including nonsquarefree
\(q\). The sum over the varying steps is essential.

## A square with two cutoffs

Let \(\mathcal P=\{p:k<p\le y\}\), \(w_p=\log(p/k)\),
\(\mu_0=\sum_{\mathcal P}\beta_p\), and \(\mu_1=\sum_{\mathcal P}\beta_p w_p\).
Mertens' estimate \(\sum_{p\le x}1/p=\log\log x+B+O(1/\log x)\) gives
\[
 \mu_0\sim bk/\sqrt L,\qquad \mu_1=(b^2/2+o(1))k.
\]
For the latter integrate \(k\sum_{ke^u<p\le y}1/p\) from \(0\) to
\(b\sqrt L\). The inner sum is \((b\sqrt L-u)/L+O_b(1/L)\).
Removing primes dividing \(d\) changes \(\mu_0\) by \(O_C(k/L)\).
Above \(2k\), the sum of \(\beta_p^2\) is \(O(k/L)\) by dyadic prime
counting. For the \(r=O(k/L)\) primes between \(k\) and \(2k\), the
distinct positive distances \(p-k\) give total logarithmic cost at most
\(\log((2k)^r/r!)=O(k\log L/L)\). This proves the density estimate of
(1), also for the product over all \(\mathcal P\).

Retain subsets \(A\subseteq\mathcal P_d\) satisfying both
\[
 |A|\le\mu_0+k^{2/3},\qquad \sum_{p\in A}w_p\le T=\mu_1+k^{2/3}.
\]
Define \(F=\sum_{A\ {\rm retained}}\prod_{p\in A}(-f_p)/(1-\beta_p)\),
where each factor is \(-f_p/(1-\beta_p)\). Let \(Z\) be its value when
all \(V_p=0\), and set \(W=\sum_{\mathcal P_d}V_p,\ B_d=(F/Z)^2\).
Thus \(Z\ge1\) and
\[
 (1-W)B_d\le\mathbf1_{W=0}\le B_d.                                    \tag{3}
\]
Use independent Bernoulli variables \(V_p\) of parameters \(\beta_p\)
only to compute the constant terms in the centered expansions.
Orthogonality gives \(\mathbb E_*F^2=Z=\Delta_d^{-1}\Pr_*(A_V\text{
 retained})\), where \(A_V\) is the random hit set. Indeed the squared
norm of each product equals \(\prod_{p\in A}\beta_p/(1-\beta_p)\).
On setting \(V_p=1\), the summands for \(A\) and \(A\cup\{p\}\) cancel
when both are retained and \(p\notin A\). Downward closure leaves only
sets at the boundary. By the same orthogonality,
\[
 \mathbb E_* WF^2\le \mu_0\Delta_d^{-1}
 \Pr_*\left(W>\mu_0+k^{2/3}-1\ \text{or}\
 \sum w_p V_p>T-b\sqrt L\right).
\]
Both events have probability \(\exp(-\Omega_b(k^{1/3}/\sqrt L))\) or
less. Indeed use weights \(a_p=1\) or \(w_p/(b\sqrt L)\) in \([0,1]\).
The log moment generating function of the centered sum at \(0<t<1\)
is at most \(\mu_0t^2\), by \(e^x-1-x\le x^2\) there. The excess in
either event is at least \(c_b k^{2/3}/\sqrt L\) above its mean.
Choosing \(t\) a sufficiently small constant times \(k^{-1/3}\)
gives the bound. Consequently both sides of (3) have model means
\((1+o(1))\Delta_d\).

To apply (2) we need a single coefficient bound for **all** steps.
Over the full \(\mathcal P\), the number of retained sets is at most
\[
 e^T\prod_{p\in\mathcal P}(1+e^{-w_p})
 \le \exp(T+\mu_0)=\exp((b^2/2+o(1))k).
\]
Expand \(F\) first over this full family, replacing each coefficient by
its absolute value. The sum is at most this count times
\(\prod_{\mathcal P}(1-\beta_p)^{-1}=\exp(o(k))\).
Square this envelope, and for the lower bracket multiply also by
\(1+\mu_0+\sum_{\mathcal P} f_p\) as a formal polynomial with positive
coefficients. Reduce repeated factors using
\(f_p^2=(1-2\beta_p)f_p+\beta_p(1-\beta_p)\), taking absolute coefficients,
whose sum is at most one. Omitting primes dividing \(d\) and dividing by
\(Z^2\) can only reduce these coefficient bounds. Thus each bracket has
coefficients bounded termwise by a common envelope of total mass
\(\exp((b^2+o(1))k)\), with supports of size \(O(k/\sqrt L)\).

For either bracket \(B\), define
\[
 E_{d,i}(q;B)=\sum_{\substack{n\in J,\ (n,d)=1\\q\mid n+id}}B(n)
       -\frac{|J|\varphi(d)}{dq}\mathbb E_*B.
\]
The constant term is precisely the model mean. The triangle inequality
and (2) give \(\sum_{d:(q,d)=1}|E_{d,i}(q;B)|/H\le
\exp((b^2+o(1))k)\) over our steps. At \(q=1\) discard the steps where
either absolute error exceeds \(H\exp(-k/L^{1/4})\). Their count is at
most \(\exp((b^2+o(1))k)\). Since \(\varphi(d)/d\ge1/(\omega(d)+1)\)
by ordering the distinct prime divisors, the error is negligible
relative to the main term. Now (3) proves (1).

## Prime terms among the survivors

Fix \(\tau>0\) with \(b^2+2\tau<\alpha\), let \(D=e^{\tau k}\), and
choose \(\sigma>0\) with \(b^2+2\tau+\sigma<\alpha\).
Sum the upper-bracket error bound over \(i\) and all \(q\le D^2\)
supported above \(y\), coprime to \(d\). Outside at most
\(\exp((b^2+2\tau+\sigma+o(1))k)\) steps,
\(\sum_{i,q}|E_{d,i}(q;B_d)|\le H e^{-\sigma k}\).
Exclude also the earlier exceptional steps. Write
\(M=|J|\varphi(d)\mathbb E_*B_d/d\sim S_d\).

Take squarefree \(u\le D\) supported on primes above \(y\) coprime to
\(d\), including \(1\). Put \(G=\sum_u1/\varphi(u)\). Choose real
weights by the triangular system
\[
 x_l=\sum_{u:l\mid u}\lambda_u/u=\frac{\mu(l)}{\varphi(l)G}
\]
on the same set, with \(\mu\) the Möbius function. Inversion gives
\(\lambda_u=\mu(u)u\sum_{v:uv\ {\rm allowed}}1/\varphi(v)\,/(\varphi(u)G)\),
so \(\lambda_1=1\) and \(|\lambda_u|\le u/\varphi(u)=1+o(1)\) uniformly
by \(\sum_{p\mid u}1/p\le\log D/(y\log y)\).
A prime term exceeds \(D\). Its indicator on rough starts is bounded by
\(B_d(n)(\sum_{u\mid n+id}\lambda_u)^2\) on the coprime domain.
Summing gives main term
\[
 M\sum_{u,v}\frac{\lambda_u\lambda_v}{[u,v]}
 =M\sum_l\varphi(l)x_l^2=M/G
\]
by expanding \((u,v)=\sum_{l\mid u,v}\varphi(l)\). Each lcm has at most
\(3^{\omega(q)}=\exp(o(k))\) representations, so the summed absolute
error over all positions is at most \(H e^{-\sigma k+o(k)}\).

To see \(G\gg k/\log k\), restrict the primes to \(y<p\le\sqrt D\),
\(p\nmid d\). Without the size restriction on products, the mass is
\(\prod(1+1/(p-1))\sim\log D/(2\log y)\) by Mertens, since omitted
divisors of \(d\) have reciprocal sum \(o(1)\) in this range.
Normalizing assigns independent inclusion probabilities \(1/p\).
The expected log product is at most \(\tfrac12\log D+O(1)\) by
\(\sum_{p\le x}(\log p)/p=\log x+O(1)\). By Markov at least
\(1/2-o(1)\) of this mass lies below or at \(D\).
Thus the total number of prime incidences is \(O(S_d\log k)\).

For square divisors \(p^2\) with \(y<p\le D\), use the upper bracket
with \(q=p^2\), omitting \(p\mid d\) since the starts are coprime.
The sum is at most \(kM\sum_{p>y}p^{-2}+He^{-\sigma k}=o(S_d)\).
For \(p>D\) the unrestricted count is \(O(k(H/D+\sqrt H))=o(S_d)\)
by summing \(H/p^2+1\) through \(\sqrt H\). So all but \(o(S_d)\)
starts have squarefree terms. Markov's inequality with four times an
upper bound for the mean prime count proves the half-proportion claim.

## Remaining obstacle

This proves abundance at a cutoff larger than \(k(\log k)^\gamma\)
for every fixed \(\gamma\), still below \(k^{1+\epsilon}\) for every
fixed \(\epsilon>0\). Even the typical steps may have exceptional starts.
To settle little-o one must exclude every prime progression of unbounded
length at every fixed exponential height, or construct such a family at
one height exponent. A next test is transfer at \(y=k^{1+\epsilon}\).
Then \(\mu_1=k(\epsilon-\log(1+\epsilon))\log k+O_\epsilon(k)\)
by the same integral. The absolute coefficient estimate above now costs
\(\exp(O_\epsilon(k\log k))\), beyond the exponential supply of steps.
It gives no such transfer. A signed estimate or a different sieve is needed.
