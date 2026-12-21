# Hyperfield cubic study · checked handoff

This note checks several proposed inferences in the live experiment. It is separate from the frozen inputs. The general implication remains unresolved here.

## What the failed proofs teach us

1. **Deleting inverse pairs can lose the witness.** Panel 01 expanded the field factorization into the desired target $T$ plus inverse pairs. In the sign hyperfield let $T=\{+\}$ and $u=+$. Then $0\in T\boxplus u\boxplus(-u)$ by choosing $-$ from the last pair, but $0\notin T$. This refutes the deletion rule. It says nothing against the cubic implication itself.
2. **Scalar distributivity gives the other inclusion.** Write $1\in a\boxplus b$ and $P=a^2b\boxplus ab^2$. The expansion in panels 03 and 04 gives membership of $1$ in $a^3\boxplus b^3\boxplus P\boxplus P\boxplus P$. Since $ab\in P$, the desired set is a subset of this expanded set. It remains to realize the prescribed choice in all three places simultaneously. The worker-only diagnosis isolated the same gap.
3. **The tropical example satisfies the conclusion.** In the min tropical convention, zero is $\infty$, one is real $0$, and each element is its own additive inverse. In fact the entire tropical case follows directly. Membership of $\infty$ in a sum of at least two terms is equivalent to the minimum occurring at least twice. A unique minimum persists under addition of larger terms. For repeated minima, first sum the remaining terms to a value $v$ at least the minimum, then choose $v$ from the two minima and cancel. For two terms simply choose $\infty$ from their sum. If $x,y,z$ attain their minimum $m$ twice, at least two cube terms attain $3m$ and the mixed term $x+y+z$ is at least $3m$. The conclusion follows, including when $m=\infty$.
4. **The standard phase hyperfield is already covered.** For phases with addition defined by taking phases of sums of arbitrary positive-length representatives, this is $\mathbb C/\mathbb R_{>0}$. Apply the [compatible representative proof](../quotient/README.md). A proposed counterexample in this model needs an arithmetic or convention check before any further search.

## What to try next

The [singleton proof and enumeration](README.md) remove every triple with a singleton pair sum and all hyperfields through eight elements. A finite search at size nine needs three multiplicative group types of order eight, namely $C_8$, $C_4\times C_2$, and $C_2^3$. Test only nonzero triples with three multivalued pair sums after checking all axioms. A positive result on these tables would still leave the universal witness-selection problem open.
