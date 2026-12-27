# Erdős 200 and the missing estimate

**Open target.** For the [original question](https://www.erdosproblems.com/200), let $L(N)$ be the longest arithmetic progression of primes with positive common difference and last term at most $N$. Prove or disprove $L(N)=o(\log N)$. All logarithms are natural.

Equivalently, for every fixed $C>1$, eventually there is no progression of $m+1$ primes ending below or at $\exp(Cm)$. Indeed a failure of little-o gives some $\epsilon>0$ and arbitrarily large $N$ with $L(N)\ge\epsilon\log N$. Take $m=L(N)-1$ and any $C>\max(1,2/\epsilon)$. Conversely such progressions for one fixed $C$ contradict little-o. A construction of $m$ rather than $m+1$ terms also suffices after increasing $C$.

## Elementary bound

**Established for every progression.** Write the terms as $a+id$ for $0\le i<k$.
If $a<k$, the term at index $a$ is $a(1+d)$, composite. Hence $a\ge k$.
Equality is possible, for example $3,5,7$. For every prime $p<k$ the first
$p$ terms would cover all residues modulo $p$ if $p\nmid d$. Every term is
strictly larger than $p$, so the zero residue is impossible. Thus

$$
\prod_{p<k}p\mid d,\qquad \log N\ge\log d\ge\sum_{p<k}\log p=(1+o(1))k
$$

for $k\to\infty$, by the prime number theorem. Bounded lengths are harmless.
This proves **$L(N)\le(1+o(1))\log N$**. The missing improvement to little-oh
would require exclusion at *every* fixed exponential scale. A density tending
to zero can still allow a single exceptional progression.

## What the solver can take as input

Put $m=k-1$. The divisibility statement gives $d\ge\exp((1+o(1))m)$.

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
