# A countable counterexample candidate for the cubic hyperfield question

**Status.** GPT-6.3 Astra proposed this construction in the authorized retry on First Proof Batch 3, Problem 5. This is a reconstruction and check of the argument. The two blind review requests returned service errors. There is no claim of novelty or formal verification. Keep this note out of subsequent blind trials.

**Question.** In a commutative hyperfield, does $0\in x\boxplus y\boxplus z$ imply
$$
0\in x^3\boxplus y^3\boxplus z^3\boxplus(-xyz)\boxplus(-xyz)\boxplus(-xyz)?
$$

The proposed negative answer uses a free construction. The crucial point is that forcing associativity need only add *witnesses for existing four-term relations*. One can do this without creating any new relation of length six on the original elements.

## Relations and the initial obstruction

Take an abelian multiplicative group $G$ with a specified element $-1$ of order two. Let $T$ be a collection of unordered triples, allowing repetitions and closed under common scaling. A diagram is a finite forest of trivalent vertices decorated by triples in $T$. Join two ports only when their labels are opposite. Unjoined ports are the boundary. Allow isolated cancelling pairs and the empty forest. Denote the multisets that occur as boundaries by $N$.

A connected tree with $v$ vertices has $3v-2(v-1)=v+2$ boundary ports. An isolated pair has the same count with $v=0$. Thus for $c$ components and $v$ vertices the boundary size is $v+2c$. In particular a nonempty diagram with at most six boundary ports has at most four vertices.

Start with $G=\{\pm a^i b^j:i,j\in\mathbb Z\}$ with $a,b$ independent and $T$ the orbit of $(a,b,-1)$. Set
$$
L=(a^3,b^3,-1,ab,ab,ab).
$$
Interpret group labels as signed Laurent monomials in independent indeterminates $A,B$. The sum of boundary monomials is the sum of vertex contributions since all internal pairs cancel. Each vertex contributes a signed monomial times $A+B-1$. But
$$
A^3+B^3-1+3AB=(A+B-1)(A^2+B^2+1-AB+A+B).
$$
The quotient is unique in the Laurent polynomial domain and has six distinct terms. Four signed monomials cannot represent it. Hence $L\notin N$.

## Why adjoining one witness is safe

Suppose $P=(u,v)$, $Q=(w,s)$ and $(P,-Q)\in N$. Extend the group by an independent infinite cyclic generator $t$ and close the old triples and $(P,-t),(Q,-t)$ under all new scalings.

Consider a diagram for an old boundary of length at most six minimizing the number of new vertices. Heights are exponents of $t$. Old vertices have equal heights, new ones have heights $(k,k,k+1)$. Call the last port the tip.

* **Two tips cannot meet.** Their multipliers would be opposite, say $\lambda,-\lambda$. The other ports then have labels $(\lambda R,-\lambda S)$ with $R,S\in\{P,Q\}$. Use the scaled old relation or two cancelling pairs to replace the two vertices. To check acyclicity, remove the adjacent vertices first. No remaining component can touch two of the four cut ports, since its connecting path would have made a cycle in the original tree. Reattaching those disjoint branches to a forest stays acyclic, even when the replacement is disconnected. A cancelling pair simply splices the corresponding ends. This contradicts minimality.
* **Negative heights cannot occur.** At the least negative height every incident vertex has at least two ports of that height. All these ports are internal. The induced edge subgraph has minimum degree two, impossible in a finite nonempty forest.
* **The only possible maximum is a star.** If a new vertex exists, the maximum height is positive. Its tips must attach to old vertices. A connected block of $k$ old vertices at that height has $k+2$ outward ports. They all meet distinct tips because a new vertex has just one tip. Thus $2k+2\le4$, forcing $k=1$ and exhausting all four vertices. All six remaining ports are boundary ports, so the maximum height is one.

Write the central triple as $t(p,q,r)$ for $(p,q,r)\in T$. The six ports are three pairs scaled respectively by $p,q,r$. Two of the three pairs must be identical before scaling. Call these $(c,d)$ and the last $(e,f)$. Use the old triples $c(p,q,r)$ and $d(p,q,r)$. Attach their $rc,rd$ ports to the old diagram for $(-rc,-rd,re,rf)$, available by the hypothesis or by cancellation. Each attached triple is a separate tree with only one attachment, so the replacement is acyclic. Its boundary is exactly $(pc,pd,qc,qd,re,rf)$. This again contradicts minimality. With no new vertices, each component has constant height zero. This proves preservation.

## Completion and the hyperfield axioms

In each of countably many rounds enumerate all ordered quadruples $(u,v,w,s)$ satisfying $(u,v,-w,-s)\in N$ at the beginning of the round. Adjoin a fresh witness for each in sequence, including repeated pairs. Take unions at limit stages. Every finite diagram is present at a previous stage, so $L$ remains excluded. Every four-term diagram eventually gets a witness, since it already occurred before some round began. The group stays countable.

Adjoin an absorbing zero and put
$$
x\boxplus y=\{t\in G:(x,y,-t)\in T\}\cup\{0:y=-x\}
$$
for nonzero inputs, with zero neutral. Identical pairs give nonempty sums. Symmetry, unique inverses and scalar distributivity follow from the definitions. For nonzero labels, reversibility follows by negating and permuting a triple. When a label vanishes it reduces to neutrality or the inverse law.

For nonzero $x,y,z,w$, the statement $w\in(x\boxplus y)\boxplus z$ is equivalent to $(x,y,z,-w)\in N$. Forward, glue two triples along the intermediate value, or take two cancelling pairs if that value is zero. Backward, use the witness for $(x,y)$ and $(-z,w)$, negating the second triple. Symmetry of the boundary proves associativity for nonzero output.

If $x,y,z$ are nonzero, then $0\in(x\boxplus y)\boxplus z$ precisely when $-z\in x\boxplus y$, equivalently $(x,y,z)\in T$. Indeed a zero intermediate value would give the singleton $\{z\}$, which excludes zero. The other bracketing gives the same criterion by permuting the triple. When any input is zero, each bracketing reduces to the hypersum of the other two inputs.

Finally, every hypersum with output $w$ gives a diagram for its inputs together with $-w$, omitting zero labels. Induct on a binary bracketing, starting with a cancelling pair for a nonzero singleton and the empty diagram for zero. At an internal node attach the defining triple, or a cancelling pair for a zero input or output. A vanished intermediate value needs no gluing. These attachments join separate trees, so no cycle arises.

Now $(a,b,-1)\in T$ gives the hypothesis. The desired conclusion at $(x,y,z)=(a,b,-1)$ would give a diagram for $L$, which was excluded throughout. This is the proposed counterexample.
