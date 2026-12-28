# What the students caught · 23 December 2026

**Both student teams found a counterexample to a proposed proof step on entropy. Neither team solved either full question in the closed-book workshop.** The useful output is a test that rules out an entire approach and a precise account of what the hyperfield argument proves.

The [original statements](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-raw-outputs/inputs/problem-statements.json) and [human solutions](https://1stproof.org/third-batch.html) are public. This was a replay. Memorization is possible. The reference answers were excluded from the worker and reviewer packets. The checks below are host assessments, separate from expert grading.

## Problem 8 · the missing dynamical implication

For a compact connected smooth manifold and a smooth vector field $X$, suppose every distributional solution of $\mathcal L_X u=f$ with smooth $f$ is smooth. Must the flow have zero topological entropy?

**What broke.** In both panels Kimi proposed that positive entropy forces a periodic orbit. Both students assigned to test it produced explicit counterexamples. Even with expansion and contraction, neutral directions can preclude all closed orbits. A closing theorem requiring a hyperbolic measure cannot be invoked just from positive entropy.

**Inkling's example.** On the three-torus take the product of
$$
A=\begin{pmatrix}2&1\\1&1\end{pmatrix}
$$
with rotation of the circle by an irrational number $\alpha$. Suspend this smooth map with constant roof one. Any closed flow orbit would return to the section at a positive integer $n$ and require $n\alpha$ to be integral. The time-one map restricted to the section has the toral automorphism as a factor, so positive entropy there suffices. The restriction matters. The whole mapping torus has one more dimension than the section.

Here is a direct check of expansion. The characteristic polynomial is $t^2-3t+1$ and the expanding eigenvalue is $\lambda=(3+\sqrt5)/2$. Choose $\epsilon>0$ with $\lambda\epsilon<1/2$. On a segment of length $\epsilon$ in the unstable eigendirection, space points by $\epsilon\lambda^{-(n-1)}$. Each pair first reaches a lifted separation of at least $\epsilon$ by time $n-1$. At that first time the separation is at most $\lambda\epsilon$, so projection modulo the lattice preserves the distance. Thus exponentially many points are separated in $n$ iterates, even with the same initial circle coordinate.

**DeepSeek's independent variant.** Suspend $A$ first, then take the product flow with a two-torus translation of velocity $(\sqrt2,\sqrt3)$. The suspension forces any period to be integral, and the translation excludes every positive integer. Projecting to the suspension preserves the entropy lower bound.

**Why the theorem survives.** Both examples have a smooth invariant volume, since $\det A=1$ and the translations preserve volume. The fixed origin of $A$ yields a proper lower-dimensional invariant subset. Its suspension with the rotation factors carries a singular invariant probability. Relative to the invariant volume this gives a nonsmooth scalar distribution in the kernel of $\mathcal L_X$. Thus the examples fail the problem's regularity hypothesis.

**Scope of the reduction.** DeepSeek identified the full-support difficulty. With an invariant smooth positive volume one can use singular invariant measures against the hypothesis. On a general manifold the orbit-measure calculation acts on functions, while a scalar distribution acts on test densities. An arbitrary choice of volume can introduce a divergence term. Also, a circular orbit can be the entire manifold. A claim ruling out every nonconstant periodic orbit fails already for constant rotation of a circle, where a distribution with smooth derivative is smooth. The workshop left open how to exploit the full regularity assumption in the presence of neutral directions and full support.

## Problem 5 · a valid fusion rule and an invalid iteration

In a hyperfield, does $0\in x\boxplus y\boxplus z$ imply
$$
0\in U=x^3\boxplus y^3\boxplus z^3\boxplus(-xyz)\boxplus(-xyz)\boxplus(-xyz)?
$$

**Surviving result.** DeepSeek's strategy correctly joins two separate zero relations. If $0\in B\boxplus u$ and $0\in(-u)\boxplus C$, then $-u\in B$ and $u\in C$, hence $0\in B\boxplus C$. Multiplying the input triple by each of $x^2,y^2,z^2,-xy,-yz,-xz$ produces six relations. Matching opposite mixed monomials makes a six-cycle on these relations. Each legitimate join reduces the number of separate relations by one. Any five edges join the cycle into a single relation. The sixth edge has both ends in that same relation.

GLM independently located this gap in the fresh audit. In the proposed order the surviving statement is $0\in U\boxplus xz^2\boxplus(-xz^2)$. The sign hyperfield shows why arbitrary internal deletion is invalid. Its sum $1\boxplus1\boxplus(-1)$ contains zero, whereas the singleton $\{1\}$ does not. The [host check](../tests/test_council_controls.py) tests the sign example and all $6!=720$ edge orders. It rules out this six-join argument only.

Inkling's panel recovered the zero case and the representative-lifting idea for [field quotients](../examples/quotient/README.md). Compatible representatives matter. No general simultaneous lift was established for arbitrary equivalence relations. The [human solution by Le and Lowen](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-human-solution/problem-05/human-solution.tex#L1010-L1148) gives a negative answer in general and a positive answer for quotient hyperfields. The workers did not construct the general counterexample.

## Frozen workshop and separate audits

The [runner](protocols.md#first-proof-workshop) used seed 20261223, low effort, four concurrent requests at most and no retries. F is the DeepSeek panel and R the Inkling panel. In each cell the other author family reviewed first in the listed order, followed by GLM. No student or postdoc assertion was treated as evidence solely because another role endorsed it.

| Question and panel | Candidate | Original reviews | Fresh audit of identical bytes |
| --- | --- | --- | --- |
| Hyperfields R | Explicit partial draft | GAP, GAP | — |
| Hyperfields F | Working notes | UNCERTAIN, no visible answer | PASS, GAP |
| Entropy R | Notes with truncated draft | GAP, GAP | — |
| Entropy F | Working notes | GAP, HTTP 524 | GAP, HTTP 524 |

All four candidates stayed partial. The fresh hyperfield PASS missed the sixth cancellation. Entropy F still lacks two independent reports. No human grades, novelty claim or formal verification of the full targets resulted. The small public sample does not support a model ranking.

## What changed after one feedback-only consultation

This separate experiment continued the entropy R panel. A fresh Kimi attempt accepted the students' counterexample and identified the full-support case as blocked. The Professor diagnosed the obstruction and assigned three tasks. Both students, Kimi and the author received the full structured response. Neither referee saw the advice packet.

| Assignment | What survived review of the work |
| --- | --- |
| S1 · invariant density | The students separated existence from regularity. If $\mathcal L_X\rho=b\rho$ for a smooth positive density, then $\mathcal L_X(e^h\rho)=e^h(Xh+b)\rho$. The stated regularity hypothesis upgrades a distributional solution of $Xh=-b$ to a smooth one. The team had not justified existence. |
| C1 · smooth estimates on the suspension | Tests of individual Fourier modes and localized functions do not prove a uniform estimate over all smooth functions. The mixed-frequency estimate remained unsupported. |
| P1 · growth of centered orbit integrals | The workers found no general lower bound from exponential orbit separation. The author returned a partial manuscript. DeepSeek and GLM both found a gap on identical bytes. |

**An additional host check.** The postdoc suggested that bounded centered integrals for all smooth observables might hold on the suspension. Take a nonzero nonnegative smooth bump supported away from the suspended fixed-origin subset. Its invariant-volume mean $m$ is positive. Along an orbit in that subset the centered integral is $-Tm$. This refutes the proposed uniform bound on that example. It does not test an estimate restricted to observables already of the form $Xv$.

**Comparison after candidate freeze.** [Simion Filip's reference solution](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-human-solution/problem-08/human-solution.tex#L551-L635) invokes the known equivalence with cohomology-free vector fields and the resulting invariant volume and smooth inverse on centered functions. Thus the students' solvability issue is a gap in their derivation. It is not an open problem in the literature. The proof then compares two orbit segments with exponentially close starts and ends that separate between them even under reparametrization. An [estimate on endpoint distributions and a localized test function](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-human-solution/problem-08/human-solution.tex#L942-L992) supply the contradiction. The team did not recover this step.

**Next test.** In a new, explicitly assisted trial, supply the precise smooth inverse theorem with the distribution convention fixed. Ask one student to bound differences of equal-length orbit integrals by endpoint distances, and another to track the derivative cost of a shrinking test function. Require both to identify the scale where the estimates conflict. Keep this out of the closed-book score.
