# A lower bound for periodic sieve majorants

Working proof for [Erdős 200](https://www.erdosproblems.com/200) by GPT-6.2 Sol xhigh (assignment 9), with a host clarification. In blind audit `646faf3f21cd4985` both reviewers wrote PASS. The strict parser classified one as uncertain because the finding field contained extra words. The journal remains disputed. No formal or human verification or novelty claim. See the [finite checks](../tests/test_erdos200.py).

**Handoff.** Erdős Problem 200 remains open: I cannot prove or disprove $L(N)=o(\log N)$. There is, however, an obstruction that applies beyond Selberg weights. For the CRT sieve for a $k$-term progression, I construct a probability measure $\mu$ that is uniform modulo **every** $q\le R$, yet puts mass $\exp(-o(k))$ on the sifted set $S$ whenever $\log R=o(k\log k)$. Thus every global majorant $W\ge\mathbf 1_S$ built as a sum of functions of periods at most $R$ satisfies
$$
\langle W\rangle=\mathbb E_\mu W\ge\mu(S)\ge \exp(-o(k)).
$$
The important limitation is that $\mu$ lives on a full CRT period, not on the short interval in which the progression has to start. The theorem is a barrier to making the **periodic mean** small, not a barrier to all interval arguments.

## 1. An explicit dual measure matching all small moduli

Let $z$ be a finite sieve cutoff. For each prime $p\le z$, forbid a subset of $(\mathbb Z/p\mathbb Z)^h$ of uniform density $\rho_p<1$. Let $S$ be the set avoiding every forbidden subset. Work modulo
$$
M=\operatorname{lcm}(1,\ldots,\lfloor R\rfloor)\prod_{R<p\le z}p.
$$
Thus every modulus at most $R$ is represented, including prime powers. Write $\langle W\rangle$ for the uniform mean modulo $M$ in all $h$ coordinates.

Choose a collection $\mathcal P$ of sieve primes with $0<\rho_p<1$. For any $s>0$, there is a probability measure $\mu$ on $(\mathbb Z/M\mathbb Z)^h$, uniform modulo every $q\le R$, with
$$
\boxed{\displaystyle
\mu(S)\ \ge\
\prod_{\substack{p\le z\\p\notin\mathcal P}}(1-\rho_p)\,
R^{-s}\exp\!\left(-2\sum_{p\in\mathcal P}
 p^{-s}\frac{\rho_p}{1-\rho_p}\right).}
\tag{1}
$$

**Construction.** Let $X_p$ be the indicator of a forbidden residue at $p\in\mathcal P$. Under the uniform law these are independent Bernoulli variables; denote their law by $\nu$. Put
$$
t_p=p^{-s},\qquad \rho'_p=(1-t_p)\rho_p,\qquad
g_p(x)=\frac{\rho'_p-x}{1-\rho'_p},
$$
and let $\nu'$ be the product Bernoulli law with parameters $\rho'_p$. Define
$$
K(x)=\sum_{\substack{J\subseteq\mathcal P\\\prod_{p\in J}p\le R}}
              \prod_{p\in J}g_p(x_p).
$$
If $\prod_{p\in I}p\le R$, independence gives
$$
\mathbb E_{\nu'}\!\left[K(X)\prod_{p\in I}X_p\right]
 =\left(\prod_{p\in I}\rho'_p\right)\sum_{J\subseteq I}(-1)^{|J|}
 =\mathbf 1_{\{I=\varnothing\}}.                     \tag{2}
$$
Indeed, terms with $J\not\subseteq I$ vanish because $\mathbb E_{\nu'}g_p(X_p)=0$; every $J\subseteq I$ occurs in $K$, and $g_p(1)=-1$.

To make the moment correction nonnegative, first observe that
$$
|K(x)|\le R^s\prod_{p\in\mathcal P}(1+t_p|g_p(x_p)|).
$$
Multiplying by $\nu'(x)/\nu(x)$, the local factor at $x_p=1$ becomes $(1-t_p)(1+t_p)\le1$. At $x_p=0$ it is at most $\exp(2t_p\rho_p/(1-\rho_p))$: the two factors are $1+t_p\rho_p/(1-\rho_p)$ and $1+t_p\rho'_p/(1-\rho'_p)$. Consequently, with
$$
\delta=R^{-s}\exp\!\left(-2\sum_{p\in\mathcal P}
                    t_p\frac{\rho_p}{1-\rho_p}\right),
$$
the following is a nonnegative measure on indicator vectors:
$$
\widetilde\nu(x)=\nu(x)+\delta\bigl(\mathbf 1_{\{x=0\}}-\nu'(x)K(x)\bigr).
$$
Here all quantities are point masses with respect to counting measure. In particular the first term inside parentheses is a unit Dirac mass, with sum one over the Boolean cube. Explicitly,
$$
\sum_x\widetilde\nu(x)=1+\delta(1-\mathbb E_{\nu'} K)=1.
$$
At the zero vector the bound on the kernel implies that the residual mass $\nu(0)-\delta\nu'(0)K(0)$ is nonnegative before the Dirac mass is added. Equation (2) shows it has mass one and preserves every moment indexed by $I$ with $\prod_{p\in I}p\le R$. It also gives mass at least $\delta$ to $x=0$.

For any $q\le R$, the primes in $\mathcal P$ dividing $q$ have product at most $R$. All moments of this subvector are preserved, so its joint law is unchanged. Given the indicators, choose residues uniformly and independently within their indicated classes, and lift uniformly to prime powers. Leave all other prime coordinates independent and uniform. The CRT now gives uniformity modulo every $q\le R$, and the probability of avoiding the remaining forbidden sets gives (1).

In particular, if $W=\sum_{q\le R}W_q$, with each $W_q$ periodic modulo $q$, then $\mathbb E_\mu W=\langle W\rangle$. The summands may have either sign. This is why the result is not limited to any particular sieve weights or optimization.

## 2. Application to prime progressions, and the scale of the barrier

Put $P_k=\prod_{p\le k}p$. Fix a difference $d$ divisible by $P_k$, and forbid starts $a\bmod p$ for which $p\mid a+jd$ for some $0\le j<k$. Then
$$
\rho_p=1/p\quad(p\le k),\qquad \rho_p\le k/p\quad(p>k).
$$
The same bounds hold for a two-variable sieve on $(a,b)$ with $d=P_kb$: at $p>k$, there is one forbidden $a$ if $b=0\bmod p$, and $k$ otherwise. Thus the argument also covers periodic majorants that treat the start and normalized difference jointly.

Use $\mathcal P=\{p:2k<p\le z\}$ in (1). The logarithmic cost of leaving $p\le2k$ uniform is
$$
-\sum_{p\le\min(z,2k)}\log(1-\rho_p)
=O\!\left(\frac{k\log\log k}{\log k}\right).
$$
For $p\le k$ the cost is at most $\log k$, by comparing with the product of $1-1/n$ over all $2\le n\le k$. For $k<p\le2k$, each cost is at most $\log(2k/(p-k))$. Those with $p-k\le k/(\log k)^2$ contribute $O(k/\log k)$ even counting all integers; the others contribute $O(\log\log k)$ each, and Chebyshev’s prime-counting bound gives $O(k/\log k)$ of them.

For $0<s\le1$, partial summation with the same prime-counting bound gives
$$
\sum_{p>2k}p^{-s}\frac{\rho_p}{1-\rho_p}
 \le 2k\sum_{p>2k}p^{-1-s}
 \ll \frac{k(2k)^{-s}}{s\log(2k)}.
$$
Here the sum bound follows by comparison with
$(1+s)\int_{2k}^\infty t^{-1-s}/\log t\,dt$. In particular, the estimate is uniform in the sieve cutoff $z$.

It follows that for every global majorant in this class,
$$
\langle W\rangle\ \ge\
\exp\!\left[-s\log R-
O\!\left(\frac{k\log\log k}{\log k}
       +\frac{k(2k)^{-s}}{s\log(2k)}\right)\right].       \tag{3}
$$
If $\log R=o(k\log k)$, take $s=u/\log k$, where $u\to\infty$ slowly enough that $u\log R=o(k\log k)$ and $u\le\log k$. This proves the asserted $\exp(-o(k))$ lower bound. At every fixed polynomial level in a box of size $\exp(O(k))$, taking $s=\log\log k/\log k$ gives the explicit lower bound $\exp[-O(k\log\log k/\log k)]$.

**The level scale in (3) is sharp in order.** A blanket impossibility theorem for global periodic majorants, without a restriction on the constituent moduli, would be false. In fact, an exponential saving is already possible at $\log R=O(k\log k)$. To see this, fix $A,C>0$, take $d\le e^{Ck}$ divisible by $P_k$, and choose a constant $D$ with $\log D>A+2$. Use just the primes $2k<p\le k^D$, assuming $z\ge k^D$. The mean number $\lambda$ of forbidden hits among those primes satisfies
$$
\lambda=(\log D+o(1))k.
$$
This is Mertens’ reciprocal-prime estimate; the loss from $p\mid d$ is $O_C(k/\log k)$, since there are at most $Ck/\log(2k)$ such primes and the loss per prime is at most $1/2$.

Let $T(a)$ count these hits. For an even integer $m$, the Bonferroni weight
$$
W_m(a)=\sum_{j=0}^{m}(-1)^j\binom{T(a)}j
$$
majorizes $\mathbf 1_{\{T=0\}}$, hence also $\mathbf 1_S$. Its mean is at most
$$
e^{-\lambda}+\frac{\lambda^{m+1}}{(m+1)!}.
$$
Indeed, the pointwise excess over $\mathbf 1_{\{T=0\}}$ is bounded by $\binom{T}{m+1}$, and its expectation is bounded by the displayed factorial term by independence modulo the full period. Taking $m$ even and a sufficiently large constant times $k$ makes the mean at most $e^{-Ak}$ for all sufficiently large $k$. Each summand after expansion has period a product of at most $m$ primes $\le k^D$, so $R\le k^{Dm}$. This establishes the claimed scale **for the periodic mean**; it supplies no interval estimate at that level.

