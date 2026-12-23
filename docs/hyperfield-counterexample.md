# A hyperfield counterexample to First Proof, Batch 3, Problem 5

[Original question](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-raw-outputs/inputs/problem-statements.json)

Let $\mathbb{H}$ be a hyperfield with multivalued addition operator $\boxplus$. Let $x, y, z \in \mathbb{H}$ be elements. Suppose that $0 \in x \boxplus y \boxplus z$. Does it then follow that

$$
0 \in x^3 \boxplus y^3 \boxplus z^3 \boxplus -xyz \boxplus -xyz \boxplus -xyz\text{?}
$$

## Solution

No. We construct a hyperfield in which addition is determined by lines. The key is to arrange that $x,y,z$ are collinear and that $x^3,y^3,xyz$ are collinear, but $z^3$ is off the latter line.

### 1. Constructing the lines

We first construct a torsion-free abelian group $G$, written additively, and a subset $D\subset G$ such that every nonzero element of $G$ has a unique representation as an ordered difference of two elements of $D$.

Start with $G_0=\mathbb Za\oplus\mathbb Zb\oplus\mathbb Zt$ and
$$
D_0=\{0,a,b,\;3a-t,3b-t,a+b-t\}.
$$
All ordered differences of distinct elements of $D_0$ are different. Indeed, the differences within the first triple are
$\pm a,\pm b,\pm(a-b)$, and those within the second triple are
$\pm3(a-b),\pm(2a-b),\pm(2b-a)$. These twelve elements are distinct. The differences between triples have $t$-coordinate $1$ or $-1$. An equality between two differences of the same orientation would force either identical ordered pairs or a common nonzero difference within the two triples, which the lists rule out.

Here is an extension step that preserves this uniqueness property. Given a pair $(K,E)$ with unique ordered differences, let $d\in K\setminus\{0\}$ be unrepresented. Pass to $K\oplus\mathbb Zu$, with $u$ a fresh generator, and add $u,u+d$ to $E$. The differences between these two new points are $d,-d$, distinct by torsion-freeness and both previously unrepresented. The differences from new to old points have $u$-coordinate $1$. An equality
$$
(u+\epsilon d)-e=(u+\epsilon' d)-e',
\qquad e,e'\in E,\quad \epsilon,\epsilon'\in\{0,1\},
$$
forces identical pairs if $\epsilon=\epsilon'$, and would represent $d$ or $-d$ as an old difference otherwise. Negating gives uniqueness for differences with $u$-coordinate $-1$ as well. Thus the extension preserves uniqueness and adds no point of $K$ to $E$.

Starting from $(G_0,D_0)$, enumerate the nonzero elements of $G_0$ and apply the extension step to each one still unrepresented when reached. Take the union to obtain $(G_1,D_1)$. Repeat with $G_1$, then $G_2$, and so on; each group is countable. In the final union $(G,D)$, every nonzero element is represented because it belongs to some $G_n$, and uniqueness persists because any two representations would already coexist at some stage. Also, no extension adds a point from the group it extends, so
$$
D\cap G_0=D_0,\qquad\text{in particular }-t\notin D.
$$

Use $G$ as the point set, with lines the translates $D+s$ for $s\in G$. Two distinct points $p,q$ lie on a unique line: the unique difference representation $p-q=d_1-d_2$ gives the unique translate $s=p-d_1=q-d_2$. Two translates with distinct parameters $s,s'$ meet in exactly one point, by the unique representation of $s'-s$ as $d_1-d_2$. Each line has at least six points.

### 2. The hyperfield

Set $\mathbb H=G\sqcup\{\mathbf 0\}$, where $\mathbf 0$ is the hyperfield zero, distinct from the point $0\in G$. Multiplication on points is the group operation of $G$, so the point $0\in G$ is the multiplicative identity. Make $\mathbf 0$ absorbing. Define addition by
$$
\mathbf 0\boxplus p=\{p\},\qquad
p\boxplus p=\{\mathbf 0,p\}\quad(p\in G),\qquad
p\boxplus q=L(p,q)\setminus\{p,q\}\quad(p,q\in G,\ p\ne q),
$$
where $L(p,q)$ is the line through $p,q$. Addition is commutative, with the first rule also covering $\mathbf 0\boxplus\mathbf 0$.

Here are the hyperfield axiom checks. All sums are nonempty, and $\mathbf 0\in p\boxplus q$ holds exactly when $p=q$, so every element is its own additive inverse. Reversibility follows because $r\in p\boxplus q$ is symmetric in all three entries: for three points it holds exactly when they are all equal or are distinct and collinear; with a zero entry it holds exactly when the other two entries are equal.

For associativity, extend addition to sets by taking unions. A triple with a zero entry is immediate, and a triple of equal points has either grouping equal to $\{\mathbf 0,p\}$. For two equal points $p,p$ and a distinct point $q$, both groupings give $L(p,q)\setminus\{p\}$: grouping the equal pair first gives $\{q\}\cup(p\boxplus q)$, while grouping the distinct pair first gives
$$
\bigcup_{d\in L(p,q)\setminus\{p,q\}}\bigl(L(p,q)\setminus\{p,d\}\bigr)
=L(p,q)\setminus\{p\},
$$
since there are at least two choices of $d$.

For three distinct collinear points $p,q,r$ on $L$, grouping $p,q$ first gives $\{\mathbf 0,r\}$ from the intermediate point $r$, and $L\setminus\{d,r\}$ from each intermediate point $d\in L\setminus\{p,q,r\}$. Since there are at least two such $d$, the result is $L\cup\{\mathbf 0\}$, independent of grouping. Finally, for three noncollinear points $p,q,r$, grouping $p,q$ first gives exactly the points outside the three lines $L(p,q),L(q,r),L(r,p)$. Indeed, for each $d\in L(p,q)\setminus\{p,q\}$, the line $L(d,r)$ meets those three lines only at $d$ and $r$, which the sum excludes. Conversely, for any point $v$ outside the three lines, $L(v,r)$ meets $L(p,q)$ in a point $d\ne p,q$, so $v\in d\boxplus r$. This description is symmetric, proving associativity in the last case.

The nonzero multiplication is an abelian group operation. Multiplication by any point acts on $G$ by translation, which carries lines to lines and preserves all the addition rules. This gives distributivity as an equality of sets. Multiplication by $\mathbf 0$ is also distributive since every sum is nonempty. Thus $\mathbb H$ is a hyperfield.

### 3. The counterexample

Take $x,y,z$ to be the points $a,b,0\in G$, respectively. They are distinct points on $D$, so $z\in x\boxplus y$ and hence $\mathbf 0\in x\boxplus y\boxplus z$.

The points corresponding to $x^3,y^3,z^3,xyz$ are respectively
$$
P=3a,\qquad Q=3b,\qquad R=0,\qquad W=a+b.
$$
They are distinct. The line $L=D+t$ contains $P,Q,W$, but not $R$, since $-t\notin D$. Every intermediate point $d\in P\boxplus Q$ belongs to $L\setminus\{P,Q\}$. Since $R\notin L$, the sum $d\boxplus R$ does not contain $\mathbf 0$. It also contains no point of $L$: the line $L(d,R)$ meets $L$ only at $d$, and $d$ is excluded from the sum. In particular,
$$
(P\boxplus Q\boxplus R)\cap\{\mathbf 0,W\}=\varnothing.
$$

But $-W=W$ and $W\boxplus W\boxplus W=\{\mathbf 0,W\}$. By associativity, the proposed six-term sum groups into $P\boxplus Q\boxplus R$ and this last set. A sum of two sets contains $\mathbf 0$ exactly when they intersect, because each element is its own unique additive inverse. The two sets are disjoint, so the proposed six-term sum does not contain $\mathbf 0$.

## Provenance and checks

GPT-6.2 Sol at xhigh effort, assignment 2 of four parallel postdocs numbered from zero, produced this proof before the advisory consultation. Its prompt suggested formal null sums, tree proofs and universal constructions. The postdoc received the problem and two failed arguments. It received no reference answer or other postdoc output. The statement was public, so prior model exposure is possible. No novelty claim is intended.

DeepSeek V4.1 Flash and GLM 5.3 independently returned PASS on the same manuscript in audit `9952698517524ffb`. Only math delimiters and line endings have been adapted here. The [seed check](../tests/test_hyperfield_geometry.py) verifies the initial differences and separation. The infinite completion and associativity rely on the argument above. This is a natural-language proof, without formal verification or human grading.
