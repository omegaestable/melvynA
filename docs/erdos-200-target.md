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

The [fixed-step formulation](erdos-200-signed.md) separates low products
by elementary period estimates. Its missing bound concerns a signed sum
on starts for every step. The following older proposal counts pairs.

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

## A narrower sufficient test for the finite region

Fix $C>1$ and choose $A>1$ after $C$. It suffices to exclude locally
admissible pairs at the **single height** $H=\lfloor e^{Cm}\rfloor$ with
$(m-1)d\le H/2$ for all sufficiently large $m$, for every such $C$.
Indeed, a counterfamily of prime progressions at height $e^{C_0m}$
would, after dropping the first term as above, still supply a pair for any
fixed $C>C_0$. Eventually $e^{C_0m}<H/2$ and the forced primorial step
exceeds $m^A$. Increasing the height preserves the same terms and residues.
The start interval now has length at least $H/2-\lfloor m^A\rfloor$.
Thus no separate theorem about an exceptionally short last interval is
needed for this route to little-o. This does not imply the proposed
quantitative bound for every triangle at its original height.

**A failed shortcut.** For fixed $d$ and $m<p\le m^A$ with $p\nmid d$,
the forbidden starts are the $m$ distinct residues $-id$ for $0\le i<m$.
The number of allowed classes is $p-m$. In
[Gallagher's larger sieve, Theorem 1](https://matwbn.icm.edu.pl/ksiazki/aa/aa18/aa1819.pdf#page=1)
the collision denominator on an interval of length $L$ therefore uses
$\sum_{p}\log p/(p-m)-\log L$. This follows directly from Cauchy–Schwarz
on the counts in the allowed classes. Summing over all integers
$1\le p-m\le m^A$ bounds the first term by
$A\log m\,(1+A\log m)$. It is too small for positivity when
$\log L\asymp m$. Replacing $p-m$ by $m$ gives no valid bound of $m$
starts per step. Even the algebraic remainder $O(m^{3-A})$ in that
calculation need not tend to zero when $2<A\le3$.

For a finite check take $m=5,A=3,d=30,N=10245$. Among the 10,000 starts
from 126 through 10125, exactly 24 avoid all primes through 125 on all
five terms. The incorrect formula gives less than 9. This tests the formula,
not a claim for sufficiently large $m$.

## When a compatible residue pattern fits the endpoint window

Here is a test for a proposed obstruction based on prescribing the same
residue at many primes. Write $Q=\prod_{p\le k}p$, $X=(k-1)Q$, fix
$1/2<\theta<1$, and take
$B=\lfloor(M-\lfloor M^\theta\rfloor-1)/X\rfloor=1$.
For fixed $\eta>0$ let $P=\prod_{k<p\le(1+\eta)k}p$. Prescribe
$MQ^{-1}\equiv k\bmod p$ for every prime in this product. Then
$P\mid M-kQ$. These conditions prevent any of $M-jQ$ for $0\le j<k$
from having a factor in this band.

* If $\eta>1$, the prime number theorem gives $\log P=(\eta+o(1))k$
  while $\log Q=(1+o(1))k$. Since $B=1$ implies $M\le2X+M^\theta$,
  we have $M=O(X)$ and $|M-kQ|<P$ eventually. The only possible lift
  is $M=kQ$, which is composite. This applies even when $P<e^{Ck}$.
* If $0<\eta<1$, let $M=kQ+P$. Then $P=o(Q)$, $M^\theta=o(Q)$
  and $M-X=Q+P>M^\theta$, while $M<2X$ eventually. Thus $B=1$ and
  $M$ is a unit modulo $Q$. All $k$ terms avoid primes through
  $(1+\eta)k$. This constructs integers only. No primality claim follows.

The change at $\eta=1$ concerns this specific pattern. The argument gives
no conclusion at equality or for freely varying residues. An obstruction
based on the full sieve must also treat primes beyond the prescribed band.
