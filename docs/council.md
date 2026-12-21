# First Proof research notes · 100 assignments

These checks concern two public questions in the [evaluation protocol](evaluation.md). They were made separately from the worker prompts. The retained statements below stop short of the full problems.

## Hyperfield cubic implication

**The zero case is settled.** Panel 2 isolated the case $xyz=0$. By symmetry take $z=0$. Then $0\in x\boxplus y$ gives $y=-x$ by uniqueness of the additive inverse. Hence $y^3=-x^3$, and all three copies of $-xyz$ are zero. The target sum contains zero.

**A smaller exact target.** For $xyz\ne0$, put $a=-x/z$ and $b=-y/z$. Multiplying through by the nonzero scalar $-1/z$ turns the input triple into $(a,b,-1)$. Distributivity by one scalar preserves the hypothesis, and scaling the conclusion uses its cube. By reversibility the remaining problem is exactly
$$
1\in a\boxplus b\quad\Longrightarrow\quad
1\in a^3\boxplus b^3\boxplus ab\boxplus ab\boxplus ab.
$$
The reverse reduction takes the triple $(a,b,-1)$. The three occurrences of $ab$ cannot be collapsed. A proof that zero lies in a larger set after expanding and adding inverse pairs does not show membership in the target. The next concrete test for a proposed finite counterexample is to check this two-variable implication on a table whose hyperfield axioms have been verified.

Panel 6 suggested the sign and Krasner tables. The [independent enumeration](../tests/test_council_controls.py) checked every ordered triple. All 13 eligible sign triples and all five eligible Krasner triples passed, including $(0,0,0)$. A specialist's suggestion that the all-zero triple fails the hypothesis was incorrect. The [separate quotient argument](../examples/quotient/README.md) proves a more general restricted result.

## Random graph geodesics

**A failed multiplicity argument.** Panel 9 suggested joining two complete binary trees of depth $k$ by one edge at the roots. This graph has $4^k$ ordered left-to-right leaf pairs, yet each fixed pair has just one shortest path because the entire graph is a tree. The independent breadth-first path counter checked this for depths 1 through 6. Even cycles also need care. An external shortcut can make a pair of antipodal arcs cease to be shortest.

**The unresolved estimate.** For two fixed disjoint sets of sizes $a,b$, the chance of no cross edge in $G(n,c/n)$ is $(1-c/n)^{ab}$. Panel 7's conditional version requires an exposure history that leaves those edges independent with their original law. Choosing sets from an already sampled shortest path can reveal information about those edges. The next test is to specify the exposure history and prove that it preserves the required law, or explicitly bound the change of measure. The [earlier graph audit](../examples/graph-audit/README.md) records the required outer probability estimate.
