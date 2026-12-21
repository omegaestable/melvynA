# The cubic implication when one pair has a unique sum

This is a direct argument for a subclass of First Proof Batch 3, Problem 5. It uses only ordinary commutative hyperfield axioms. Keep it outside benchmark prompts. It has not received independent review.

**Lemma.** Suppose $0\in x\boxplus y\boxplus z$ and at least one of the three pairwise hypersums is a singleton. Then
$$
0\in x^3\boxplus y^3\boxplus z^3\boxplus(-xyz)\boxplus(-xyz)\boxplus(-xyz).
$$

**Proof.** Permute the variables so that $x\boxplus y=\{t\}$. Uniqueness of the additive inverse gives $z=-t$. We extend addition to sets by union. For every scalar $u$ we have the exact replacement
$$
\{ut\}=ux\boxplus uy.
$$
Starting with $t^3$, apply this replacement to one factor $t$ at a time, first with $u=t^2$, then with $u=xt,yt$, and finally with $u=x^2,xy,xy,y^2$. Associativity and commutativity give
$$
\{t^3\}=x^3\boxplus y^3
\boxplus (x^2y\boxplus xy^2)
\boxplus (x^2y\boxplus xy^2)
\boxplus (x^2y\boxplus xy^2).
$$
Each parenthesis equals $\{xyt\}$ by the same replacement. Now $xyt=-xyz$ and $z^3=-t^3$. Adding $z^3$ gives the required membership. No distributive equality between two multivalued sums was used.

**Corollary.** The implication holds in every stringent hyperfield, meaning that $a\boxplus b$ is a singleton whenever $b\ne -a$. Indeed, the only case left has $x=-y$, $y=-z$, and $z=-x$. Thus $x=y=z=-x$. The six terms are all equal to the self-inverse element $x^3$, so pair them and choose zero in each pair.

**Search consequence.** A counterexample must have three nonzero coordinates and all three pair sums multivalued. It must also have a non-opposite pair. Normalizing that pair to $1\in a\boxplus b$ leaves $b\ne -a$ and forces each of $a\boxplus b$, $a\boxplus(-1)$ and $b\boxplus(-1)$ to be multivalued. For a general hyperfield the expansion above can give membership in a larger sum with three independently chosen mixed terms. Recovering the prescribed three copies of $ab$ is the unresolved step.

## Exhaustive finite check through eight elements

Run `python examples/singleton/check.py`. The multiplicative group of a commutative hyperfield of size at most eight is cyclic or the Klein four group. For each such group the script chooses every possible $-1$ with square one. For nonzero triples it encodes $0\in a\boxplus b\boxplus c$ by one bit per orbit under permutations and common scaling. This loses no tables because every hyperfield has both symmetries. Reversibility recovers $a\boxplus b$ by testing triples $(a,b,-c)$ for each nonzero output $c$. The additive identity and the chosen inverse fix all cases involving zero.

Conversely, permutation symmetry and scaling by $-1$ give reversibility for the reconstructed table, and common scaling gives scalar distributivity. The script checks nonemptiness and associativity on all ordered nonzero triples. Triples involving zero associate by the identity law. It then tests the original six-term target on every eligible unordered triple with repetition, including those covered by the lemma.

| Multiplicative group | Labelled tables | Eligible triples | Remaining after lemma and self-inverse case |
| --- | ---: | ---: | ---: |
| C1 | 2 | 5 | 0 |
| C2 | 5 | 26 | 8 |
| C3 | 9 | 91 | 42 |
| C4 | 22 | 372 | 256 |
| V4 | 26 | 448 | 336 |
| C5 | 43 | 1,243 | 870 |
| C6 | 489 | 21,237 | 17,732 |
| C7 | 932 | 59,676 | 48,622 |

The run found no counterexample among 83,098 eligible triples across 1,528 labelled tables. Isomorphic tables may occur repeatedly. This is a computational check, with no claim of novelty or formal certification.
