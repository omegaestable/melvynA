# Progressions avoiding small primes

Working proof for [Erdős 200](https://www.erdosproblems.com/200) by GPT-6.2 Sol xhigh (assignment 11), with a host clarification. In blind audit `8ba10a9071824bc5` both reviewers wrote PASS. The strict parser classified one as uncertain because the finding field contained extra words. The journal remains disputed. No formal or human verification or novelty claim. See the [finite checks](../tests/test_erdos200.py).

**The little-$o$ assertion remains open. The simultaneous-survivor question has a positive answer.** For every fixed $C>1$, there is a $\gamma>0$ such that, for every sufficiently large $k$, a $k$-term progression of height at most $e^{Ck}$ survives sieving by **every** prime up to $k(\log k)^\gamma$. Thus at a fixed height exponent $C>1$ there is no largest linear multiple of $k$ that can be sieved.

The key count, with $D=\prod_{p\le k}p$, is
$$
\#\{1\le t\le X:\ p\nmid 1+iDt\ \text{for all }p\le y,\ 1\le i\le k\}
=(1+o(1))X\prod_{k<p\le y}(1-k/p).
\tag{1}
$$
Here $X=\lfloor e^{(C-1)k/2}\rfloor$ and $y=k(\log k)^\gamma$. The flaw in obtaining (1) directly from the Chinese remainder theorem is that its full period is much longer than $X$. The proof below instead controls the moduli needed for truncated inclusion–exclusion, using their small prime factors and the Weil bound.

## 1. The sharp linear range in exponential rate

Call a progression $y$-rough if none of its terms is divisible by a prime at most $y$. If $p\le\min(y,k)$, then $p\mid d$ is necessary: otherwise the first $p$ terms cover all residue classes modulo $p$. Consequently, for a fixed $A>0$, an $Ak$-rough progression has
$$
\log\bigl(a+(k-1)d\bigr)\ \ge\
\log(k-1)+\sum_{p\le \min(A,1)k}\log p
=(\min(A,1)+o(1))k.
$$
This is sharp **as an exponential rate**. For $A\le1$, take $d=\prod_{p\le Ak}p$ and $a=d+1$. For $A>1$, (1) attains every height exponent $C>1$, even with a superlinear cutoff. In particular the minimum log-height, divided by $k$, tends to $\min(A,1)$. This rate statement does not assert attainment at the exact boundary $e^{\min(A,1)k}$.

## 2. A short-interval estimate for the sieve

Fix $C>1$, and put
$$
\eta=(C-1)/2,\qquad \gamma=\min(1,\eta/16384),\qquad
X=\lfloor e^{\eta k}\rfloor,\qquad y=k(\log k)^\gamma.
$$
All limits below hold for fixed $C$. For $k<p\le y$, let $I_p$ be the indicator of the set $\{-D,-2D,\ldots,-kD\}$ modulo $p$, and put
$$
\beta_p=k/p,\qquad f_p(t)=I_p(t^{-1})-\beta_p,
$$
with $0^{-1}=0$. The bad event at $p$ has indicator $I_p(t^{-1})$, including when $t=0\bmod p$. Also $f_p$ has mean zero modulo $p$ and $|f_p|\le1$.

We will prove the following estimate, uniform over squarefree $q>1$ composed of primes in $(k,y]$:
$$
\log q\le 70\gamma k\log\log k
\quad\Longrightarrow\quad
\left|\frac1X\sum_{t=1}^X\prod_{p\mid q}f_p(t)\right|
\ll \exp\left(-\frac{\log X}{32(\log k)^{1/4}}\right).
\tag{2}
$$

**Local correlations.** Write $e_p(u)=e^{2\pi i u/p}$. The normalized Fourier coefficients of $I_p$ have total absolute sum at most $3+\log p$: the geometric-sum bound gives, for nonzero frequency $r$, a bound $1/(2|rD|_p)$, where $|\cdot|_p$ is the least absolute residue. The constant coefficient is $\beta_p$. Hence
$$
f_p(t)=\sum_{r\ne0}\widehat I_p(r)e_p(rt^{-1}).
$$
For distinct shifts $s_1,\ldots,s_m\bmod p$, the Weil bound gives
$$
\left|\frac1p\sum_{t\bmod p}\prod_{\ell=1}^m f_p(t+s_\ell)\right|
\le 3m(3+\log p)^m p^{-1/2}.
\tag{3}
$$
Indeed, after Fourier expansion the phase away from the poles is
$\sum_{\ell=1}^m r_\ell/(t+s_\ell)$, with every $r_\ell\ne0$. It has $m$ simple poles, so it is not of Artin–Schreier form; the complete additive-character sum off the poles is bounded by $2m\sqrt p$. The convention at the poles adds at most $m$ to the bound before normalization. In particular, for $m\le(\log k)^{1/4}$, (3) is at most $p^{-1/3}$ for all sufficiently large $k$, uniformly over $k<p\le y$.

**Shortening the modulus.** If $q\le X^{1/2}$, complete periods have mean zero by CRT and the incomplete period costs at most $q/X$. Otherwise factor
$$
q=q_0q_1\cdots q_J,\qquad X^{1/8}\le q_0\le X^{1/4},\qquad q_j\le X^{1/4}.
$$
To do this, group primes greedily until each group reaches $X^{1/8}$, leaving at most one smaller group at the end. Each prime is less than $X^{1/8}$ for large $k$. Thus $J\le 8\log q/\log X+1$; our constants and $\log X\ge\eta k/2$ give
$$
m:=2^J\le(\log k)^{1/4}.
\tag{4}
$$

Here are the differencing details. Set $H=\lfloor X^{1/3}\rfloor$ and $F_j(t)=\prod_{p\mid q_j}f_p(t)$. If $G$ is $q_j$-periodic and $|G|,|F|\le1$, averaging shifts by $h q_j$ and applying Cauchy–Schwarz gives
$$
\left|\mathbb E_{t\le X}G(t)F(t)\right|^2
\le E+\frac2H\sum_{h=1}^H
\left|\mathbb E_{t\le X} F(t)F(t+hq_j)\right|,
\qquad E\ll X^{-1/3}.
\tag{5}
$$
All functions here are real. To see the error, replace the original average by the average of the $H$ shifted sums, at cost $O(Hq_j/X)$. After Cauchy–Schwarz, expand the square; the diagonal costs $1/H$, and shifting the off-diagonal averages back to $[1,X]$ costs another $O(Hq_j/X)$.

Apply (5) successively to remove $F_1,\ldots,F_J$. After $j$ steps the remaining factors are evaluated at the shifts $\sum_{i\le j}\epsilon_i h_iq_i$, with $\epsilon_i\in\{0,1\}$. Products of shifted copies of the factor being removed are still periodic modulo $q_j$. More explicitly, just before step $j$, fix the earlier shifts and let $B$ be the multiset of their subset sums. In (5) use exactly
$$
 G(t)=\prod_{b\in B} F_j(t+b),\qquad
 F(t)=\prod_{i\in\{0,j+1,\ldots,J\}}\prod_{b\in B} F_i(t+b).
$$
Only the first product must be periodic modulo $q_j$. It is discarded by Cauchy?Schwarz. The second is duplicated at arguments differing by $h_jq_j$, replacing $B$ by the multiset union of $B$ and $B+h_jq_j$. In particular we never require cancellation in the autocorrelation of a factor shifted by its own period. When only one prime divides the modulus the complete-period argument already applies for large $k$.

If $T_j$ is the average over the first $j$ shift choices of the absolute value of the remaining normalized sum, Jensen gives $T_{j-1}^2\le E+2T_j$. In particular,
$$
T_0\le 3(T_J+E)^{1/2^J}
\quad\text{when }T_J+E\le1.
\tag{6}
$$
This follows by backwards induction, using $E\le T_J+E$.

At the last step only $F_0$ remains. Completing the $t$-average modulo $q_0$ costs $O(q_0/X)$. The absolute complete average is bounded by the product of the absolute local correlations modulo $p\mid q_0$. We can average this nonnegative product over uniform shifts modulo $q_0$ at a multiplicative cost at most $(1+q_0/H)^J\le2$. For a given $p\mid q_0$, two different shifts coincide with probability $1/p$: their difference is a nonzero linear form in the $h_i\bmod p$, since the $q_i$ are coprime to $p$. Thus the probability of any collision is at most $\binom{m}{2}/p$. On the complementary event use (3); on a collision use the bound $1$. CRT now gives
$$
T_J\le O(q_0/X)+2\prod_{p\mid q_0}
       \left(p^{-1/3}+\binom m2/p\right)
\le O(q_0/X)+2q_0^{-1/4}.
$$
The last inequality is uniform by (4) and $p>k$. Since $q_0\ge X^{1/8}$, (6) proves (2).

## 3. Inclusion–exclusion and the construction

Let $n=\#\{p:k<p\le y\}$, and write
$$
\mu=\sum_{k<p\le y}\beta_p,\qquad
\Delta=\prod_{k<p\le y}(1-\beta_p),\qquad
U=\frac{k\log\log k}{\log k}.
$$
Partial summation using $\pi(v)\le 2v/\log v$ for large $v$ gives $\mu\le(2\gamma+o(1))U$. We also have
$$
-\log\Delta\le 2\mu+O(k/\log k)\le 5\gamma U
\tag{7}
$$
eventually. For $p>2k$ use $-\log(1-\beta_p)\le2\beta_p$. For $k<p\le2k$, the primes with $p-k\le\sqrt k$ contribute $O(\sqrt k\log k)$. On a dyadic shell $h/2<p-k\le h$ with $h\ge\sqrt k$, Brun–Titchmarsh bounds the number of primes by $O(h/\log k)$, and each summand is at most $\log(4k/h)$. Summing the shells gives $O(k/\log k)$.

Take $r$ to be the largest odd integer at most $32\gamma U$. For any set of at most $r+1$ primes, its product has log at most $70\gamma k\log\log k$, using $\log y\le2\log k$. Expand the intersection indicator as $\prod_p(\beta_p+f_p(t))$. Estimate (2) shows that its normalized count differs from $\prod_p\beta_p$ by at most $O(2^{r+1}\exp(-\log X/[32(\log k)^{1/4}]))$. More precisely the factor is $2^j$ for a set of size $j$. The sum of these factors over all sets used satisfies
$$
\log\left(\sum_{j\le r+1}2^j\binom nj\right)
=O_C\left(\frac{k(\log\log k)^2}{\log k}\right).
$$
This follows from $n\ll k(\log k)^\gamma/\log k$ and the binomial bound $\binom nj\le(en/j)^j$. Therefore the total error from (2) is $o(\Delta)$ by (7).

Bonferroni bounds the desired normalized count between the truncations at $r$ and $r+1$. In the independent model with probabilities $\beta_p$, the same two truncations bracket $\Delta$; their difference is at most
$$
\frac{\mu^{r+1}}{(r+1)!}
\le \left(\frac{e\mu}{r+1}\right)^{r+1}
\le e^{-10\gamma U}=o(\Delta),
$$
using $\mu\le3\gamma U$ and $r+1\ge31\gamma U$ eventually. This proves (1). The primes $p\le k$ impose no further condition, since $1+iDt\equiv1\bmod p$.

In particular there is a surviving $t$. A deterministic construction is to take the least such $t$ in $[1,X]$, and set $d=Dt,\ a=1+d$. Its endpoint satisfies
$$
1+kDt\le 1+kDX=\exp\big((1+\eta+o(1))k\big)<e^{Ck}.
$$
If desired, the survivors can be made **all composite**: multiply the progression by a prime between $y$ and $2y$. This preserves roughness and uses only $O(\log y)=o(k)$ of the spare log-height.

## 4. The step still missing for Erdős Problem 200

Green–Tao proves existence for every fixed length; it does not provide prime progressions of unbounded length at a fixed exponential height. The exact little-$o$ assertion is equivalent to the following finite exclusion statement:

> For each fixed $C>0$, for all sufficiently large $k$, there is no progression with endpoint $M\le e^{Ck}$, first term $a>\sqrt M$, and no prime divisor at most $\sqrt M$ in any term.

Such a survivor would consist entirely of primes. Conversely, if the little-$o$ assertion fails, there are prime progressions of unbounded length $k$ and height $M\le e^{Ck}$ for some fixed $C$. Retain the last $\lfloor k/2\rfloor$ terms. They all exceed $\sqrt M$ for large $M$, since their first term is at least $M/2$; the height is still exponential in the retained length with a fixed exponent.

This identifies the distinction: **a superlinear cutoff at fixed exponential height is provably compatible with simultaneous survival; exclusion at the primality cutoff is not proved.** The explicit finite exclusion above is the remaining step, not a consequence of the CRT density or of the short-interval estimate (2).