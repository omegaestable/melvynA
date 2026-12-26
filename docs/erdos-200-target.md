# Erdős 200 and the missing estimate

**Open target.** For the [original question](https://www.erdosproblems.com/200), let $L(N)$ be the longest arithmetic progression of primes with positive common difference and last term at most $N$. Prove or disprove $L(N)=o(\log N)$. All logarithms are natural.

Equivalently, for every fixed $C>1$, eventually there is no progression of $m+1$ primes ending below or at $\exp(Cm)$. Indeed a failure of little-o gives some $\epsilon>0$ and arbitrarily large $N$ with $L(N)\ge\epsilon\log N$. Take $m=L(N)-1$ and any $C>\max(1,2/\epsilon)$. Conversely such progressions for one fixed $C$ contradict little-o. A construction of $m$ rather than $m+1$ terms also suffices after increasing $C$.

## What the solver can take as input

Let the terms be $a+id$ for $0\le i\le m$, all prime. If $p\le m$ is prime and $p\nmid d$, one of the first $p$ terms is divisible by $p$. It must equal $p$. At any positive index this would force an earlier prime to be smaller than $p$, which alone is possible. The decisive observation is that the **next** multiple occurs $p$ indices later and may fall outside the progression.

To remove this boundary case, first apply the argument to $p\le m/2$. Two terms are then divisible by $p$, an impossibility. Thus $d$ is divisible by the primorial through $m/2$. By the prime number theorem, $d\ge\exp((1/2+o(1))m)>m$ for large $m$. Now for every $p\le m$ the term equal to $p$ could only be the first. The term at index $p$ would be a larger multiple of $p$, again impossible. Hence all primes through $m$ divide $d$ and $d\ge\exp((1+o(1))m)$.

For any fixed $A>1$, drop the first term. The remaining $m$ terms all exceed $m^A$. Write $u=a+d$. For primes $p\le m$, we have $p\mid d$ and $p\nmid u$. For $m<p\le m^A$, none of $u+id$ for $0\le i<m$ can be divisible by $p$.

## What would suffice

Count positive pairs $(u,d)$ satisfying just these local conditions and $u>m^A$, $u+(m-1)d\le N$. Call the count $T_A$. The fraction of allowed residue pairs at each prime is

$$
s_p=\begin{cases}
(p-1)/p^2 & p\le m,\\
(p-1)(p-m+1)/p^2 & m<p\le m^A.
\end{cases}
$$

In the second range, $d=0\bmod p$ gives $p-1$ choices of $u$. Each of the other $p-1$ differences excludes exactly $m$ residues. The Chinese remainder theorem multiplies the fractions on a full period. For $S=\prod_{p\le m^A}s_p$, the prime number theorem and Mertens' prime reciprocal estimate give

$$
\log S\le-\sum_{p\le m}\log p-(m-1)\sum_{m<p\le m^A}1/p
=-(1+\log A+o(1))m.
$$

**Unproved step.** The finite triangle need not sample a full period. A bound $T_A\le \exp(o_A(m))N^2S/(2m)$ uniform in the relevant range would suffice. For fixed $C$ choose $\log A>2C$ and $N\le\exp(Cm)$. The upper bound tends to zero, forcing the integer count to vanish. It suffices to consider $N$ large enough to fit the forced primorial step.

This is a conditional reduction assembled from the campaign's finite-region proposal and elementary estimates. It makes no novelty claim. The next test is whether a proposed error bound controls even one exceptional pair in the actual triangle. A rough composite progression could disprove a proposed sieve bound without settling the prime question. The [weighted approach](erdos-200-weighted-program.md) is an alternative line of investigation.
