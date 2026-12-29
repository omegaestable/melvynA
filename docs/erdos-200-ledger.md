# Erdős 200 | Five questions on prime progressions

**Open.** Let \(A(N)\) be the greatest length of an arithmetic progression
of primes at most \(N\), with positive integer step. Is \(A(N)=o(\log N)\)?
The [elementary bound](erdos-200-target.md) is \(A(N)\le(1+o(1))\log N\).
The obstacle is one exceptional progression. For every fixed \(C>1\)
one must eventually rule out **every** all-prime start in
\[
 J_d=(\sqrt H,H-(k-1)d]\cap\mathbb Z,\qquad
 H=\lfloor e^{Ck}\rfloor,\quad Q\mid d,\quad 0<(k-1)d\le H/2 .
\]
This formulation is equivalent by [the last-half argument](erdos-200-derivations.md#2-a-square-at-one-fixed-step).
Write \(Q=\prod_{p\le k}p,\ X=(k-1)Q,\ L=\log k,\ \ell=\log L\).
All logarithms are natural.

**Work first on [P21](../examples/erdos200/polynomial-cutoff.md).**
It isolates a measurable gain over the present construction. P23 has the
largest payoff and needs a uniform bound on an actual interval. P11, P15
and P20 isolate successively more specific tests for an exceptional start.
Use one question at a time, in the order below.

The [calculations](erdos-200-derivations.md) give the new deductions and
their hypotheses. The five questions remain open. Earlier proposals are
credited below by private run identifier. In particular, the Fourier
transfer and full entropy asymptotic in P21 and the distant-lift estimates
in P11 are supplied inputs.

## P21 — How many residues do the sums occupy?

Take \(C=3\). Seek \(H/4<n\le H/2,\ Q\mid d,\ 1\le d\le H/(2k)\),
\((n,d)=1\), with no prime through \(z\) dividing any \(n+id\), \(0\le i<k\).
The best proposed construction even takes \(d/Q\) prime and reaches
\[
 \log(z/k)=\sqrt{2L}+\gamma-\tfrac13+
 d_0\frac{\log L}{\sqrt{2L}},\qquad
 d_0<\frac{2\log^2 2+\pi^2/6-4\log2+1}{4}=0.20831\ldots
\]
for each fixed \(d_0\), with \(\gamma\) Euler's constant. The perturbation
can make the entropy saving coefficient \(c_b\) exceed \(4d_0\).
The error exponent per \(k\) is then
\((2d_0-c_b/2)\log L/L+O_b(1/L)\). Equality at the threshold is open.

[Section 1](erdos-200-derivations.md#1-from-random-boxes-to-entropy)
extracts uniform digits from the squared Fourier coefficients. A typical
box has \(e^{(1/4+o(1))k}\) points. Clearing denominators of a small
subset proves only \(\log|R_J|\gg k/\sqrt L\) for its image modulo \(Q\).
An exponential image with probability bounded below would give linear
residue entropy and, under the transfer, a coefficient above \(\sqrt2\).

**Limit of the method.** The original goal asks for \(z=k^{1+\epsilon}\)
for some fixed \(\epsilon>0\) and every sufficiently large \(k\).
The full entropy there is \(2(\epsilon-\log(1+\epsilon))kL+O_\epsilon(k)\),
while the saving is at most \(\log Q\sim k\). Write
\(\Lambda=2\sum_{e^2k<p\le z}(k/p)\log(p/k)\).
For \(\sqrt L\le\log(z/k)\le L\) the proposed optimal log Fourier norm
divided by mean, \(\log\inf_T(\|\widehat T\|_1/\mathbb ET)\), is
\(\Lambda+o(\Lambda)\) over real witnesses with positive mean and
nonpositive values off the good set. Using actual character biases,
the optimal log absolute error relative to the main term lies between
\(\Lambda-3k-o(\Lambda)\) and \(\Lambda-2k+o(\Lambda)\) if dependence on
each coordinate in \(e^2k<p\le e^{16}k\) is only through its hit bit.
Other coordinates are unrestricted. This leaves signed cancellation open.
Even a successful construction permits composite terms.

**Gap.** Prove or refute \(\Pr(|R_J|\ge e^{ck})\ge\eta\) for some fixed
\(c,\eta>0\) and all large \(k\). A proof permits \(2<a^2<2+c\eta\)
at \(z=k\exp(a\sqrt L)\), subject to the stated transfer.

**Sources.** Astra 7dc8c145e7274d4a, 5ea8f9ef8b0c48aa, 5f9342d78e7d48c5
and eb4d1d63b0054238. The coefficient range and random box reduction are
deductions here.

## P23 — Can a single start carry the whole square?

The [signed residual](erdos-200-sparse-hits.md) counts all-prime starts
up to \(e^{-sk+o(k)}\) for any fixed \(s>0\) with the corresponding
cutoffs. Its surviving terms have very large products. A later proposal
with freely chosen real coefficients gives error \(e^{-k}\) using only
\[
 (2-\epsilon)kL\le\omega(D)\le Kk^{3/2}/\sqrt L,\qquad
 \kappa k^2\le\log D\le Kk^2
\]
for fixed \(0<\epsilon<1\) and suitable \(K,\kappa>0\).
This uses signed cancellation. It gives no such absolute deletion rule.
[Grouping](erdos-200-grouping.md) and [the two parity sums](erdos-200-two-sums.md)
explain why that distinction matters.

The alternative Ramanujan test requires a survivor to produce a weighted
sum above \(e^{(C+1)k}\) over fractions of denominator \(>H\) with at most
\((8C+8+o(1))k/\ell\) prime factors. The odd-residue variant can be
automatic for \(k^3\)-smooth steps in \([H/(4k),H/(2k)]\) when
\(2^{v_2(d)}\le k^2\). It includes the nonunit \(d/2^{v_2(d)}\).
That obstruction leaves the test over units open.

For each step let \(S_d\) retain coprime starts in \(J_d\) avoiding
primes through \(k^2\). The [multiband estimate](erdos-200-derivations.md#4-a-common-bound-for-the-number-of-exceptions)
gives the uniform bound
\[
 |S_d|\le H\exp[-(C/(8\log2)-o(1))k\ell^2/L].
\]
It still allows exponentially many exceptions. The
[almost-every-step asymptotic](erdos-200-rough-steps.md) gives a different
conclusion. At \(z=k\exp(b\sqrt L)\), \(0<b<\sqrt{C-1}\), outside
\(e^{\alpha k}\) steps for \(b^2<\alpha<C-1\), at least half the rough
coprime starts in \((H/4,H/2]\) have squarefree terms and only \(O(\log k)\)
prime terms.

In [§2](erdos-200-derivations.md#2-a-square-at-one-fixed-step) the
truncated square has complete-period mean \(G_d\), with \(HG_d=o(G_d^2)\).
One all-prime start contributes \(G_d^2\). A translated interval can
contain a prescribed avoiding residue. The genuine interval matters.

**Gap.** Prove \(\sum_{n\in S_d}F_d(n)^2<G_d^2\) uniformly for every
fixed \(C>1\), or exhibit violations for unbounded \(k\). Success implies
little-o. A violation need not supply prime terms. A first test is
\(d=Q\,2^{\lfloor\log_2(H/(2kQ))\rfloor}\).

**Sources.** Astra 0850dd519cdc4c9c and b924f3e9081e48d3. The square
uses the dispersion argument in 27ca2f5581db486e and the
[Sol bracket](erdos-200-rough-extension.md). The support and interval
estimates come from 24001d8740b34e3a and 198c429d123a45fe. The present
test restricts the square to \(S_d\).

## P11 — Can one unit miss one whole interval?

For every unit \(r\bmod Q\) and each \(0\le i\le10\), seek a prime
\(k<p\le k^8\) dividing some \(r+tQ\) in
\([(0.15+0.1i)X,(0.95+0.1i)X]\).
The proportion of units missing any interval is at most
\(\exp[-(1/(8\log2)-o(1))k\ell^2/L]\) by §4. For all but a proportion
\(\exp[-(1/2-o(1))k\ell/L]\), every interval even has at least
\((0.8-o(1))k/\ell\) distinct hits by \(k^{1+1/\ell}\).
All missed indices of a unit lie in a cyclic triple. A single miss constrains **every**
lift \(r+vQ,\ k^2\le v\le k^8\). In particular its number of distinct
prime factors is at most \(k/L-(0.683424\ldots+o(1))k/L^2\).

[Section 3](erdos-200-derivations.md#3-how-far-a-missed-interval-can-be-constructed)
extends avoidance in a prescribed interval to every fixed
\(1<b<(8/5)e^{1/4}=2.054440\ldots\) at cutoff \(bk\).
Even a specified missed pattern through \(7k/4\) extends through
\(bk\) for \(7/4<b<(7/4)e^{5/32}\). Neither construction ensures a prime
representative in the corresponding endpoint range.

**Gap.** Couple several lifts of the same unit to force a hit in that
same interval by \(k^8\), or construct misses through \(k^8\) for
unbounded \(k\). The displayed constant is a construction limit only.

**Sources.** Sol 0195a2a890d9451c and 365fa807932f4038, Astra
e6fbc27bbbc740f2. Section 3 combines the prescribed residues with the
square bracket. Section 4 adapts 198c429d123a45fe.

## P15 — Which endpoint windows can still be empty?

Fix \(1/2<\theta<1\) and
\(B(M)=\lfloor(M-\lfloor M^\theta\rfloor-1)/X\rfloor\).
For prime \(M\le e^{Ck}\) the exact test needs a hit among \(M-jQm\),
\(1\le j<k\), through \(\sqrt{M-Qm}\) **for each** \(1\le m\le B(M)\).
Here take only \(B(M)=1\), allow all integer \(M\) coprime to \(Q\),
include \(j=0\), and lower the cutoff to \(k^3\).

Write \(M=r+tQ\). Mark \(v\) if \(r+vQ\) has a prime factor in
\((k,k^3]\). Every possible window contains \(s=k-1\). If \(s\) is
unmarked, the nearest marks \(l<s<u\), with sentinels \(-1,2k-1\),
leave exactly \(l+k\le t<u\) to test [in §5](erdos-200-derivations.md#5-two-tests-for-exceptional-starts).

This combines the positivity and interior construction tests. For prime
endpoints the earlier weighted divisor count \(J\) is positive exactly
when some earlier term is composite. In the full prime family
\(J/J_0\to1\) in density for \(J_0\sim e^{-\gamma}k^2/(4L)\).
This does not give a uniform relative floor.
For the integer bump on \((1.2X,1.6X)\), the predicted total is at most
\(\exp[-(\log3-1.08+o(1))k]\). A miss in \([1.21X,1.59X]\) for unbounded
\(k\) refutes this prediction. Near a boundary the weight can be too small.

**Gap.** Show that no \(t\) in the remaining range has \(B(r+tQ)=1\),
for every unit, or realize such a window at the stipulated height for
unbounded \(k\). A positive answer settles the one-step prime slice.

**Sources.** The prime endpoint equivalence is from 58745f1e4d1e486b.
Sol 7bba45d684cb44ec and a3e392f14ee64de6 give the divisor and bump
estimates. The common central index yields the joint test here.

## P20 — How many positions must be hit?

Fix \(C=3,\ d=Q,\ z=\sqrt H,\ y=z^{e^{-16}},\ w=z^{e^{-4}}\).
Retain starts in \(J_Q\) avoiding primes through \(y\).
Count positions hit by primes in \((y,w]\), once per position.
The proposed quartic moment in [§5](erdos-200-derivations.md#5-two-tests-for-exceptional-starts)
has decay rate \(0.0447360\). A start with at most \(0.013k\) hit
positions costs at least \(\exp[-(0.044148367\ldots+o(1))k]\).
The strict inequality between the rates gives a conditional implication.
The moment estimate is unproved.

The earlier sufficient correlation bound is \((7/250)^t\) for each
\(k/100<t\le\lfloor24k/25\rfloor\), with the signed sum over \(t\)
positions divided by \(H\binom{k}{t}\). In the centered expansion of
the quartic, each selected position uses one to four primes, disjoint
across positions. The constant per unselected factor is
\(289/20737+o(1)\). Together these give the proposed rate
\(-3-(24/25)\log(289/20737+7/250)\). A complete-period mean of zero
for the centered terms gives no bound on the screened interval.

Any positive fraction would exclude all-prime starts on this slice and
even empty the [older screened set](erdos-200-screened-starts.md), since
\(w<H^{1/3}\). A failure could still have larger prime factors.

**Gap.** Prove that every retained start hits more than \(13k/1000\)
positions, or construct exceptions for unbounded \(k\). Products assigned
to one position cannot exceed \(H\). A larger combined product across
positions leaves at most one possible start whose small factors must
still be checked.

**Sources.** The square and quartic arguments are from 5dbec8209dcd42dd
and 8284350a2b9e4ce6. The position test and product constraints come from
1be4fd4765bc41e3 and 1413de70b5414e36. Section 5 uses the exact binomial
rate to obtain the stated fraction.
