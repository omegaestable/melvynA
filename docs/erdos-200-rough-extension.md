# How far can a prime progression sieve go?

This working proof for [Erdős 200](https://www.erdosproblems.com/200) comes from GPT-6.2 Sol xhigh, assignment 16, extending [assignment 11](erdos-200-rough.md). DeepSeek and Inkling both wrote PASS in blind audit `8853104762aa4029`. One wrote `NONE.` including a period in the finding field. The strict parser recorded that report as uncertain, so the journal remains disputed. No human or formal verification or claim of novelty. Only math delimiters and line endings have changed in the proof below.

**Handoff.** Erdős Problem 200 remains open: I cannot prove or disprove $L(N)=o(\log N)$. The short-interval construction can, however, be strengthened. For every fixed $C>1$ and every
$$
0<\gamma<\frac{C-1}{2\log 2},
$$
all sufficiently large $k$ admit a $k$-term progression below $e^{Ck}$ with no prime divisor at most $k(\log k)^\gamma$ in any term. In fact, the construction gives an asymptotic count. The key improvement is to replace Bonferroni truncation by a polynomial bracket of degree $(2+o(1))\mu$, where $\mu$ is the expected number of bad primes. The CRT alone does not give this count: its full period is much longer than the interval being counted. At a polynomial cutoff $k^{1+\delta}$, even the shorter moduli used by the polynomial bracket are too large for the differencing argument below.

## 1. What is proved about the prime problem

Suppose $a,a+d,\ldots,a+(k-1)d$ are all prime. If $p\le k$ is prime and $p\nmid d$, the indices of terms divisible by $p$ form one residue class modulo $p$. Any such term must equal $p$. Thus $p\mid d$ for every $p\le k/2$, since otherwise at least two terms would equal $p$. The prime number theorem now gives
$$
d\ge \prod_{p\le k/2}p>k
$$
for all sufficiently large $k$. Consequently, if any $p\le k$ does not divide $d$, the term equal to $p$ must be the first one. If $p<k$, the term at index $p$ is then another multiple of $p$, a contradiction. Hence
$$
\prod_{p<k}p\mid d,
$$
with the only possible exception at the boundary $p=k$, when $k$ is prime and $a=k$.

Writing $M=a+(k-1)d$, we obtain $\log M\ge (1-o(1))k$, and therefore
$$
L(N)\le (1+o(1))\log N.
$$
Green–Tao gives $L(N)\to\infty$. Neither result settles the little-$o$ assertion.

## 2. A stronger short-interval construction

Fix $C,\gamma$ in the range above. Choose constants $\eta,\sigma,\Lambda$ such that
$$
2\gamma\log 2<\eta<C-1,\qquad
0<\sigma<1/10,\qquad
2\gamma<\Lambda<\frac{(1-3\sigma)\eta}{\log 2}.
$$
Set
$$
D=\prod_{p\le k}p,\qquad X=\lfloor e^{\eta k}\rfloor,\qquad
y=k(\log k)^\gamma,\qquad \mathcal P=\{p:k<p\le y\}.
$$
We will prove
$$
\#\{1\le t\le X:\ p\nmid 1+iDt\ \text{for all }p\le y,\ 1\le i\le k\}
=(1+o(1))X\prod_{p\in\mathcal P}(1-k/p).
\tag{1}
$$
The primes $p\le k$ impose no condition on $t$. For $p\in\mathcal P$, put $\beta_p=k/p$, let $I_p$ indicate $\{-D,-2D,\ldots,-kD\}\bmod p$, and define
$$
V_p(t)=I_p(t^{-1}),\qquad f_p(t)=V_p(t)-\beta_p,
$$
with $0^{-1}=0$. Then $V_p$ is exactly the bad-prime indicator, including at $t=0\bmod p$, and $f_p$ has mean zero modulo $p$.

### The short-interval estimate

Write $\mathbb E_X$ for the average over $1\le t\le X$. For some fixed $c,\epsilon>0$, uniformly over squarefree $q>1$ supported on $\mathcal P$, we have
$$
\log q\le\Lambda k\log\log k
\quad\Longrightarrow\quad
\left|\mathbb E_X\prod_{p\mid q}f_p(t)\right|
\ll \exp\!\left(-\frac{ck}{(\log k)^{1-\epsilon}}\right).
\tag{2}
$$

First, for distinct $s_1,\ldots,s_m\bmod p$,
$$
\left|\frac1p\sum_{t\bmod p}\prod_{i=1}^m f_p(t+s_i)\right|
\ll m (B\log p)^m p^{-1/2}
\tag{3}
$$
for an absolute $B$. Indeed, the normalized Fourier coefficients of $I_p$ have absolute sum $O(\log p)$, by the geometric-sum bound on an interval after dilation by $-D$. In the expansion of $f_p$ the zero frequency is absent. Away from the poles, each resulting phase is $\sum_i r_i/(t+s_i)$, with every $r_i\ne0$. The poles are simple and distinct, so the rational function is not of Artin–Schreier form. The Weil bound for the complete additive-character sum is $O(m\sqrt p)$; the convention at the poles costs at most $m$ additional terms. This proves (3). In particular the right side is at most $p^{-1/3}$ for $m\le(\log k)^{1-\epsilon}$ and all sufficiently large $k$, uniformly in $p\in\mathcal P$.

If $q\le X^{1/2}$, complete periods have mean zero by CRT, and the incomplete period costs at most $q/X$. Otherwise factor $q=q_0q_1\cdots q_J$. Choose $q_0$ by multiplying primes until it first reaches $X^\sigma$, so $X^\sigma\le q_0\le X^{2\sigma}$. Pack the remaining primes greedily into blocks of size at most $X^{1-3\sigma}$. Every block except possibly the last exceeds $X^{1-3\sigma}/y$. Hence
$$
J\le 1+\frac{\log q}{(1-3\sigma)\log X-\log y},
\qquad
2^J\le(\log k)^{1-\epsilon}
\tag{4}
$$
for some fixed $\epsilon>0$, by the strict inequality defining $\Lambda$.

Let $H=\lfloor X^{5\sigma/2}\rfloor$ and $F_j(t)=\prod_{p\mid q_j} f_p(t)$. If $G$ is $q_j$-periodic and $G,F$ are real and bounded by $1$ in absolute value, then
$$
|\mathbb E_X GF|^2
\le E+\frac2H\sum_{h=1}^H
  |\mathbb E_X F(t)F(t+hq_j)|,\qquad
E\ll H^{-1}+Hq_j/X\ll X^{-\sigma/2}.
\tag{5}
$$
To see this, average translates by $hq_j$, at boundary cost $O(Hq_j/X)$, and use Cauchy–Schwarz to discard $G$. In the expanded square the diagonal costs $1/H$; translating the off-diagonal averages back to $[1,X]$ gives the same boundary cost.

Apply (5) to discard $F_1,\ldots,F_J$ in turn. At step $j$, $G$ is the product of all the shifted copies of $F_j$, which is still $q_j$-periodic; $F$ contains the other factors. After the last step only $F_0$ remains, at the $m=2^J$ shifts $\sum_j e_jh_jq_j$, $e_j\in\{0,1\}$. If $T_j$ is the average absolute value of the remaining normalized sum after $j$ steps, Jensen gives $T_{j-1}^2\le E+2T_j$, with a common error bound $E$. Thus $T_0\le 3(T_J+E)^{1/2^J}$ when $T_J+E\le1$.

Complete the final $t$-sum modulo $q_0$, at cost $O(q_0/X)$. Averaging the resulting nonnegative absolute correlations over uniform $h_j\bmod q_0$, instead of $1\le h_j\le H$, incurs a factor at most $(1+q_0/H)^J\le2$. For each $p\mid q_0$, two distinct subset shifts collide with probability $1/p$, since their difference is a nonzero linear form in the $h_j\bmod p$. Use (3) when there is no collision and the bound $1$ otherwise. By CRT,
$$
T_J\le O(q_0/X)+2\prod_{p\mid q_0}
 \left(p^{-1/3}+\binom m2/p\right)
\le O(q_0/X)+2q_0^{-1/4}.
$$
The last inequality holds uniformly by (4) and $p>k$. Taking the $2^J$-th root, using $q_0\ge X^\sigma$, proves (2).

### A lower sieve polynomial of degree near $2\mu$

Define
$$
W=\sum_{p\in\mathcal P}V_p,\qquad
\mu=\sum_{p\in\mathcal P}\beta_p,\qquad
\Delta=\prod_{p\in\mathcal P}(1-\beta_p).
$$
Partial summation with the prime number theorem gives
$$
\mu\sim\gamma\,\frac{k\log\log k}{\log k},
\qquad -\log\Delta=\mu+O(k/\log k).
\tag{6}
$$
For the second estimate, the error for $p>2k$ is $O(\sum_{p>2k}(k/p)^2)=O(k/\log k)$ by dyadic summation. For $k<p\le2k$, the primes with $p-k\le\sqrt k$ contribute $O(\sqrt k\log k)$. On a dyadic shell $h/2<p-k\le h$, $h\ge\sqrt k$, Brun–Titchmarsh gives $O(h/\log k)$ primes, each contributing $O(\log(4k/h))$. The sum over these shells is $O(k/\log k)$.

Let $\mathbb E_*$ denote expectation with the $V_p$ replaced by independent Bernoulli variables of means $\beta_p$. Choose a fixed $\nu>0$ so small that $2(1+\nu)\gamma<\Lambda$, and put $\ell=\lceil(1+\nu)\mu\rceil$. Define the polynomial and its value at the all-zero input by
$$
Q=\sum_{\substack{A\subseteq\mathcal P\\ |A|\le\ell}}
       \prod_{p\in A}\frac{\beta_p-V_p}{1-\beta_p},
\qquad Z=Q\big|_{W=0}.
$$
The pointwise bracket is
$$
(1-W)(Q/Z)^2\ \le\ \mathbf 1_{\{W=0\}}\ \le\ (Q/Z)^2.
\tag{7}
$$
This is the gain over truncating inclusion–exclusion: both sides have degree at most $2\ell+1$ and both have independent-model mean asymptotic to $\Delta$.

To verify the latter claim, put $\alpha_p=\beta_p/(1-\beta_p)$. The centered factors in $Q$ are orthogonal across distinct subsets in the independent model, and their squared norms are $\alpha_p$. Thus
$$
\mathbb E_*Q^2=Z=\sum_{|A|\le\ell}\prod_{p\in A}\alpha_p
=\Delta^{-1}\Pr_*(W\le\ell).
$$
On setting $V_p=1$, the terms indexed by $A$ and $A\cup\{p\}$ cancel whenever $p\notin A$ and $|A|<\ell$. Only the terms of size $\ell$ not containing $p$ remain. Applying orthogonality again gives
$$
\mathbb E_*[WQ^2]
=\sum_p\beta_p\!
       \sum_{\substack{|A|=\ell\\p\notin A}}\prod_{r\in A}\alpha_r
\le \mu\Delta^{-1}\Pr_*(W=\ell).
\tag{8}
$$
The exponential-moment bound $\mathbb E_*e^{sW}\le \exp(\mu(e^s-1))$, with $s=\log(1+\nu)$, gives $\Pr_*(W\ge\ell)\le e^{-c_\nu\mu}$. Equations (7) and (8) now give the claimed means.

To transfer the bracket to $\mathbb E_X$, write its unnormalized polynomials $Q^2,(1-W)Q^2$ in squarefree monomials in the $f_p$. The identity
$$
f_p^2=(1-2\beta_p)f_p+\beta_p(1-\beta_p)
$$
does not increase the sum of absolute coefficients, since the two coefficients on the right have absolute sum at most $1$. Before squaring, the coefficient sum for $Q$ is at most $\Delta^{-1}\sum_{j\le\ell}\binom{|\mathcal P|}{j}$. By (6) and the binomial bound, the coefficient sums of both unnormalized polynomials are therefore at most
$$
\exp\!\left(O_{C,\gamma}\left(\frac{k(\log\log k)^2}{\log k}\right)\right).
$$
Every monomial uses primes with product $q$ satisfying $\log q\le (2\ell+1)\log y\le\Lambda k\log\log k$ for large $k$. Nonconstant squarefree monomials have independent-model mean zero, so (2) bounds the difference of the two expectations. The coefficient sum times the error in (2) is $o(1)$. After division by $Z^2$ the error is $o(\Delta)$. Averaging (7) proves (1).

By (6), $X\Delta=\exp((\eta-o(1))k)$, so a survivor exists for every sufficiently large $k$. Its endpoint is at most
$$
1+kDX=\exp((1+\eta+o(1))k)<e^{Ck}.
$$
These are not prime progressions supplied by the proof. Indeed, multiplying any survivor by a prime in $(y,2y)$ produces an all-composite survivor, still below $e^{Ck}$ for large $k$.

## 3. The two remaining steps

**A concrete next assignment for the polynomial cutoff.** Fix $\eta>0$. With $X=\lfloor e^{\eta k}\rfloor$, try $y=k^{1+\delta}$ for some fixed $\delta>0$, keeping $W,\Delta,Q$ as above and $\ell=\lceil(1+\nu)\mu\rceil$ for a fixed $\nu>0$. A sufficient, quantitatively testable estimate is
$$
\left|(\mathbb E_X-\mathbb E_*)[(1-W)Q^2]\right|
\le \frac{1}{2\Delta}
\quad\text{for all sufficiently large }k.
\tag{9}
$$
Indeed, the model mean is $(1-o(1))/\Delta$ by (8), so (9) would force an actual survivor. Here $\mu\sim k\log(1+\delta)$; the polynomial involves moduli with log-size of order $k\log k$. Blocking these into moduli of size at most $X$ takes $\Omega(\log k)$ blocks, so the number of shifts in (3) becomes a power of $k$, outside its useful range. The proof above does not establish (9) or an intrinsic limit on the roughness cutoff. Estimate (9) asks for control of the **signed aggregate**, rather than another termwise use of (2).

**The exact step for Erdős Problem 200.** The little-$o$ assertion is equivalent to this exclusion: for each fixed $C>0$, for all sufficiently large $k$, no progression of endpoint $M\le e^{Ck}$ has first term $a>\sqrt M$ and avoids every prime at most $\sqrt M$ in every term. Such a survivor would consist entirely of primes. Conversely, if the little-$o$ assertion fails, there are prime progressions of unbounded length $k$ with $M\le e^{Ck}$ for some fixed $C$. Their last $\lfloor k/2\rfloor$ terms all exceed $M/2>\sqrt M$ for large $k$, and the endpoint remains bounded exponentially in the retained length. This proves the equivalence. Even a positive answer to (9) would concern a much smaller cutoff and would not resolve that exclusion.