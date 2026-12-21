# Two local checks on Community C4

These checks arose from reviewing the [First Proof Community Week 2 question](https://1stproof.org/assets/docs/batch2-community-week2.tex). They are evaluator material. Neither gives a proof or a disproof of the random-graph theorem.

## A failed deterministic lemma

One draft tried to prove that a large tree neighborhood and early separation of the two geodesics leaving $x$ force a point on one of them to be far from both other sides. The following example refutes that inference.

Take the path with vertices $-5,-4,\ldots,5$ and consecutive edges. Let $x=0$, $y=5$, $z=-5$, $r=2$ and $K=1$.

- The radius-$2r$ ball around $x$ is a tree, and $y,z$ both lie outside it.
- The shortest paths from $x$ to $y$ and $z$ share only $x$. Their last common vertex has depth $0\le K$.
- The candidate witness $p=2$ has depth $r$ on the path from $x$ to $y$. But $p$ also lies on the unique shortest path from $y$ to $z$.

The distance to the union of the other two sides is zero. The proposed lower bound is $r-K=1$. The obstacle is the third side, which can retrace the first. A useful next step would need probabilistic control of its approach to the witness.

A separate issue in the initial exploration estimate is that
$$
\frac{(n/\log^{16} n)^2}{n}=\frac{n}{\log^{32} n}\longrightarrow\infty.
$$
An upper bound of this order does not establish a vanishing collision probability.

## What survives from a probabilistic reduction

Fix the outer graph law in the desired statement. For each graph, let $q_n(G)$ be the conditional probability that slimness is **at most** $\delta_n$, using the prescribed sampling of giant-component vertices and uniform shortest paths. If $\mathbb E[q_n(G)]<\epsilon^2$ under that same graph law, Markov's inequality gives
$$
\Pr\{q_n(G)\ge\epsilon\}\le\frac{\mathbb E[q_n(G)]}{\epsilon}<\epsilon.
$$
Taking complements yields the required two strict inequalities. This step is useful only with a proved estimate for the expectation. Changing the outer graph law by first sampling a triple and then conditioning on membership in the giant component can reweight graphs by their giant-component sizes. A transfer between those experiments needs justification.
