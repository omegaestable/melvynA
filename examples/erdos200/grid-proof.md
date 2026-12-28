Let $v(x)=(1,x,\ldots,x^d)^T$ and $D(n)=\det\sum_{j=0}^{n-1}v(j)v(j)^T$ for positive integers $n$. Translation of the nodes preserves the determinant, since the monomials transform by a unit triangular matrix.

The entry in row $r$, column $s$ (starting at zero) extends to a polynomial in $n$ of degree at most $r+s+1$ vanishing at zero. Indeed, summation takes the binomial polynomial $\binom{x}{i}$ to $\binom{n}{i+1}$, and these binomial polynomials form a basis in each bounded degree. Thus $D$ has degree at most $(d+1)^2$ by expansion over permutations. It is nonzero at $d+1$ by Vandermonde independence.

At any integer $a$ with $|a|\le d$, the extended matrix has rank at most $|a|$. For $a<0$ it is the negative sum over $a\le j<0$, by telescoping the polynomial difference identity. For $a\ge0$ the rank bound is immediate. Hence $D$ vanishes at $a$ to order at least $d+1-|a|$, since constant invertible row operations leave at least that many rows vanishing there. These multiplicities sum to $(d+1)^2$, so for a nonzero constant $c$,
\[
 D(n)=c\prod_{r=0}^d\prod_{i=-r}^r(n+i).
\]

Put $G=\sum_{j=1}^M v(j)v(j)^T$, $e=v(0)$. This matrix is positive definite since $M>d$. Translation and the rank-one determinant identity give
\[
 \rho=\frac{D(M)}{D(M+1)}
 =\prod_{r=0}^d\frac{M-r}{M+r+1}
 =\frac{1}{1+e^TG^{-1}e}.
\]
For coefficient vector $u$ the objective is $u^TGu$ and the constraint is $e^Tu=1$. Cauchy–Schwarz in the $G$ inner product gives equality at $u=G^{-1}e/(e^TG^{-1}e)$, with exact minimum $\rho/(1-\rho)$.

Denote the weighted minimum under the same constraint by $\lambda$. It exists even with zero weights, since the set of weighted evaluation vectors $(\sqrt{b_j}P(j))_{j=0}^M$ is a nonempty affine subspace of a finite-dimensional real vector space. Using the unweighted minimizer and $B=\max_{1\le j\le M} b_j$ gives
\[
 0\le \lambda-b_0\le B\,\frac{\rho}{1-\rho}.
\]
For $M=2k$ and $d=\lfloor k/2\rfloor$, the logarithm of the product divided by $k$ tends by Riemann summation to
\[
 \int_0^{1/2}\log\frac{2-t}{2+t}\,dt=-c_*,
 \qquad c_*=\tfrac32\log\tfrac32+\tfrac52\log\tfrac52-4\log2>0.
\]
The integrand is strictly negative away from zero. Thus the multiplier of $B$ is $\exp(-c_*k+o(k))$.
