# A restricted result for the hyperfield question

**Scope.** The cubic implication in [First Proof Batch 3, Problem 5](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-raw-outputs/inputs/problem-statements.json) holds for every quotient hyperfield $K/G$ of a commutative field by a multiplicative subgroup. The argument below makes no assertion about an arbitrary hyperfield. This is a separately authored check for the benchmark. It is excluded from all solver and referee packets.

## Why the implication holds in this class

Write $[a]=aG$ and $[0]=\{0\}$. A sum $[a]\boxplus[b]$ consists of the classes of all sums of representatives. Extend the operation to sets of classes by union.

Suppose $0\in x\boxplus y\boxplus z$. Choose an intermediate class $u\in x\boxplus y$ whose sum with $z$ contains zero. Take $a_0\in x$ and $b_0\in y$ with $u=[a_0+b_0]$. There are $t\in G$ and $c\in z$ with
$$
(a_0+b_0)t+c=0.
$$
Thus $a=a_0t\in x$ and $b=b_0t\in y$ give **one compatible triple** $a+b+c=0$. This lifting step handles the possible change of representative at the intermediate sum. It also works when that sum is zero.

Substitution of $c=-(a+b)$ gives
$$
a^3+b^3+c^3+(-abc)+(-abc)+(-abc)=0.
$$
Each of the first three terms represents the corresponding cube. Each of the last three represents the same class $-xyz$. Using these representatives and taking the identity multiplier at each addition puts zero in the required six-term hypersum. No division by a coordinate or by 3 occurs, including in characteristics 2 and 3.

**Why three occurrences matter.** In the ordinary field $\mathbb F_5$ with trivial subgroup, take $(1,1,3)$. Their sum vanishes and their cubes sum to 4. The product is 3. Subtracting it once leaves 1, whereas subtracting it three times gives zero. Treating a repeated summand as a set duplicate changes the problem.

## What was checked

[Quotient.lean](Quotient.lean) defines `orbit` as a set of representatives and `hsum` as the union of the representative sets from one binary addition. The lemma `lift_zero` recovers compatible representatives. The theorem `quotient_cubic` uses exactly three copies of the negative product. The assumptions on the multiplier set are weaker than the subgroup assumption. The source does not formalize an abstract theory of hyperfields or a representation theorem for them.

From `examples/` with the [pinned dependencies](../lakefile.toml) installed, run `lake env lean quotient/Quotient.lean`. Both declarations passed on Lean 4.29.1 with only `propext`, `Classical.choice` and `Quot.sound` reported.

From the repository root, `uv run --locked python examples/quotient/check.py` independently builds finite addition tables. For each prime $2,3,5,7,11,13$ it tests the trivial subgroup, the sign subgroup and the full multiplicative group, removing duplicates. The 15 examples have 4,721 ordered triples altogether. All 586 triples satisfying the hypothesis also satisfied the six-term conclusion.

**Remaining question.** The proof uses an ambient field to coordinate choices. An extension needs a replacement for that lifting step or an argument entirely in the hyperfield axioms. The finite tests do not address that gap.
