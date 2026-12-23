# Erdős 200: uniform polynomial-cutoff zero-mode threshold

**Status:** the structural agent derived this calculation and the analytic
agent checked it non-blind. In audit `5c9a256661c24737`, both reviewers'
prose supported the frozen candidate with SHA-256
`82e7a8c932540cf702c6d730b865be63c5f7fa92c3944d28a2b736326abde771`,
but the strict parser recorded one as uncertain because its finding field
included extra text, leaving the journal **disputed**. That reviewer also
incorrectly wrote a multiplicative `1+o(1)` estimate for `Z`; the proof
below establishes only the weaker displayed logarithmic estimate. An
earlier audit `e7eac1eb0a3b45a0` had one incomplete review. This is a
statement about a periodic mean, not a proof that the corresponding finite
search triangle is empty. No novelty or human-verification claim is made.
The calculation refines the test in local audit `5f38eaf85f5f479d`.

Fix constants \(C>1\) and \(J>1\). Let \(k\to\infty\) through integers, put
\[
N=\lfloor e^{Ck}\rfloor,\qquad y=k^J,\qquad
Q=\prod_{p\le k}p,\qquad V=\prod_{k<p\le y}p,
\]
and define
\[
B=\left\lfloor\frac{N-2}{(k-1)Q}\right\rfloor,\qquad
L_m=N-(k-1)Qm-1\quad(1\le m\le B),\qquad
X=\sum_{m=1}^B L_m.
\]
Thus \(L_m\) counts integer starts \(a\ge2\) for a \(k\)-term progression \(a,a+Qm,\dots,a+(k-1)Qm\) with endpoint at most \(N\).

For \(v=(m,V)\), let
\[
c(v)=\prod_{p\le k}\left(1-\frac1p\right)
       \prod_{\substack{k<p\le y\\p\mid v}}\left(1-\frac1p\right)
       \prod_{\substack{k<p\le y\\p\nmid v}}\left(1-\frac{k}{p}\right),
\qquad
Z=\sum_{m=1}^{B}L_m c((m,V)).
\]
By the Chinese remainder theorem, \(c((m,V))\) is exactly the mean, over a complete period in \(a\), of the indicator that no term in the fixed-\(m\) progression is divisible by a prime at most \(y\). Indeed, if \(p\mid Qm\), there is one forbidden start residue; otherwise \(p>k\) and the \(k\) forbidden residues are distinct. Therefore \(Z\) is the sum of the fixed-slice periodic zero modes, multiplied by the actual slice lengths.

**Claim.** Uniformly for \(1\le m\le B\),
\[
\log c((m,V))=-(\log J)k+o(k),
\qquad
\log Z=(2C-1-\log J)k+o(k).
\]
In particular, \(Z\to0\) if \(\log J>2C-1\).

## Proof

The prime number theorem gives \(\log Q=\theta(k)=k+o(k)\). Since \(C>1\), \(B\to\infty\) and
\[
B=\exp((C-1+o(1))k),\qquad
X\sim\frac{N^2}{2(k-1)Q}=\exp((2C-1+o(1))k).
\tag{1}
\]
The comparison for \(X\) follows directly by summing the arithmetic sequence \(L_m\); integer rounding changes the sum by \(O(N)\), negligible relative to \(NB\).

First bound the total logarithmic cost of primes just above \(k\):
\[
\sum_{k<p\le2k}-\log(1-k/p)=O(k/\log k).
\tag{2}
\]
For \(p-k\le\sqrt{k}\), compare with all integers, obtaining \(O(\sqrt{k}\log k)\). For the remainder, split \(p-k\) into dyadic shells \(h/2<p-k\le h\), where \(\sqrt{k}\le h\le2k\). Brun–Titchmarsh bounds the number of primes in such a shell by \(O(h/\log k)\); each summand is \(O(1+\log(k/h))\). Summing these dyadic bounds gives \(O(k/\log k)\). The crude first range is smaller than this for sufficiently large \(k\). For \(p>2k\), the quadratic Taylor remainder contributes
\[
\sum_{p>2k}\left|\log(1-k/p)+k/p\right|
 \ll k^2\sum_{p>2k}p^{-2}=O(k/\log k),
\tag{3}
\]
using the standard Chebyshev bound \(\pi(x)\ll x/\log x\) and dyadic summation. Also \(\sum_{k<p\le2k}k/p=O(k/\log k)\). Combining these facts with Mertens' reciprocal-prime theorem,
\[
\log c(1)
=-k\sum_{k<p\le k^J}\frac1p+o(k)
=-(\log J)k+o(k).
\tag{4}
\]
Here \(\sum_{p\le k}\log(1-1/p)=O(\log\log k)=o(k)\), and
\(\sum_{k<p\le k^J}1/p=\log J+o(1)\) for fixed \(J\).

We next verify that primes dividing \(m\) do not change the exponential rate. Their correction to \(\log c(1)\) is nonnegative and equals
\[
\sum_{\substack{k<p\le y\\p\mid m}}
 \log\!\left(\frac{1-1/p}{1-k/p}\right).
\tag{5}
\]
For \(k<p\le2k\), the sum over *all* such primes is \(O(k/\log k)\) by (2). For \(p>2k\), each term is at most \(\log 2\), and the number of such prime divisors of \(m\) is at most \(\log m/\log(2k)\). Equation (1) bounds this by \(O_C(k/\log k)\), uniformly for \(m\le B\). Thus (5) is \(O_C(k/\log k)=o(k)\) uniformly, and (4) proves the first assertion. Summing the resulting uniform bounds over \(m\), and using (1), proves the second.

The same exponential rate for \(X\) and \(Z\) holds if starts are restricted to \(a>\sqrt N\), since removing the first \(\lfloor\sqrt N\rfloor\) starts per slice removes only \(O(B\sqrt N)=o(X)\) starts; the positive weights \(c(v)\) obey the uniform bounds above.

## Scope and unresolved obligation

At \(\log J=2C-1\), the exponential-rate estimate alone is inconclusive. Above the threshold the periodic zero-mode sum is smaller than one, but the actual finite count also contains the signed sum of all nonzero Fourier modes. Controlling that signed discrepancy, for example proving it is less than \(1/2\) in absolute value, is a separate open obligation here. A small periodic mean alone cannot exclude a point in a short interval: for instance, the residue class \(1\pmod R\) has mean \(1/R\) but contains the single integer in \([1,1]\).

The structural agent found a concrete instance within this very sieve model,
using the permitted restriction \(a>\sqrt N\): take \(k=3\), \(N=23\),
\(y=5\), \(Q=6\). Only \(m=1\) can occur, with starts \(5\le a\le11\).
The four allowable start residues modulo \(30\) are \(1,7,11,17\), so
their periodic density is \(2/15\), and the zero-mode sum is
\(7\cdot2/15=14/15<1\). Yet \(a=7,11\) both survive: the progressions
are \((7,13,19)\) and \((11,17,23)\). The signed nonzero contribution
is therefore \(2-14/15=16/15\). The exact finite check appears in
[the test file](../tests/test_erdos200.py); this example does not address
the asymptotic threshold above.

The analytic agent also found an asymptotic obstruction to a uniform
*per-slice relative* error estimate. Fix \(C,J>1\), put
\(m_k=\lfloor e^{(C-1)k}\rfloor\), \(Y=\lfloor k^J\rfloor\), and
\(N_k=(k-1)Qm_k+Y\). Then \(\log N_k/k\to C\), and for large \(k\)
the last slice has exactly the starts \(2\le a\le Y\). Every one of
these starts has a prime divisor at most \(Y\), so the actual sifted
count is zero, although the full-period density \(c_{m_k}\) is positive.
Its signed nonzero-mode contribution is exactly \(-L_{m_k}c_{m_k}\).
Thus an estimate \(|\text{error}_m|=o(L_m c_m)\) uniformly over all
slices and all such heights is false even for polynomially long slices.
The argument uses the full triangle with \(a\ge2\); it does not rule out
a weighted global estimate or one restricted to \(a>\sqrt N\), nor does
it assert the same example for the exact sequence \(N=\lfloor e^{Ck}\rfloor\).

There is a stronger integrality obstruction in the **exact** asymptotic
regime of the zero-mode theorem. If \(\log J>2C-1\), then \(\log J>C\),
and uniformly for \(1\le m\le B\),
\[
0<\mu_m:=L_m c_m\le N c_m
=\exp\bigl((C-\log J+o(1))k\bigr)=o(1).
\]
For any interval of \(L_m\) starts, its actual sifted count is an integer.
Once \(\mu_m<1/2\), its absolute difference from \(\mu_m\) is at least
\(\mu_m\), whether the interval contains zero survivors or at least one.
Thus a relative error \(o(\mu_m)\) is impossible on **every** slice,
including exponentially long slices, in this parameter regime. The same
conclusion applies to any shorter positive-length subinterval, using that
subinterval's own mean \(\mu'=\ell c_m\le\mu_m\). It still
leaves open a global one-sided estimate or an absolute sum of signed errors
small enough to settle the count.

In fact, averaging the sifted count \(S\) over uniformly translated
intervals on the full CRT period gives \(\mathbb E S=\mu_m\) and
\(\Pr(S=0)\ge1-\mu_m\). Since \(0<\mu_m<1\) and \(S\) is integer,
\[
\mathbb E|S-\mu_m|=2\mu_m\Pr(S=0),\qquad
\operatorname{Var}(S)\ge\mu_m-\mu_m^2.
\]
The identities follow by separating \(S=0\) from \(S\ge1\), and by
\(S^2\ge S\). This observation was supplied by the analytic agent and
has not received a blind review.

The aggregate admits a similar diagnostic. Let \(F(A)\) count survivors
after translating every start interval by the same integer \(A\), and
average \(A\) uniformly over the common CRT period \(M\). Then
\(\mathbb E F(A)=Z\), and Markov's inequality gives
\(\Pr(F(A)>0)\le Z\). Thus when \(Z\to0\), almost all translations
have no survivors; the candidate exclusion concerns the single
distinguished translation \(A=0\). These translated intervals are used
only as periodic residue patterns and can lie outside \([1,N]\). At the
polynomial cutoff \(k^J\), survivors can be composite, so \(F(0)=0\) is
a sufficient strengthening of a prime exclusion rather than an equivalent
form of it. Writing \(E=F(0)-Z\), the inequality
\(E<1-Z\) is exactly equivalent to \(F(0)=0\), by integrality. A useful
proof must therefore control this particular signed error by independent
estimates; restating that inequality alone does not discharge the problem.

There is always at least one translation \(A_0\) with \(F(A_0)\ge1\):
choose an allowed CRT residue in one row, and translate one start to it.
Writing the finite Fourier expansion \(F(A)=Z+\sum_{r\ne0}\widehat F(r)
e(rA/M)\), the triangle inequality consequently gives
\[
\sum_{r\ne0}|\widehat F(r)|\ge1-Z.
\]
Hence taking absolute values of the individual global nonzero modes can
never prove a bound smaller than \(1-Z\), and cannot prove an absolute
error below \(1/2\) once \(Z\to0\). The same argument applied row by row
gives an absolute-mode sum at least \(1-\mu_m\) for every slice. A
successful Fourier route must retain cancellation between modes rather
than hope that all their magnitudes sum to a negligible quantity. These
aggregate observations are the analytic agent's deductions and await
blind review.

Cancellation also occurs at many **actual** triangle points. Fix
\(1<\lambda<C\) and \(v>\max\{2,\lambda\}\); set
\(D=\prod_{p\le\lambda k}p\), \(X=\lfloor(N-1)/(kD)\rfloor\), and
consider \(a=1+Dm,d=Dm\), \(1\le m\le X\). The \(k\) terms are all
\(1\bmod p\) for \(p\le\lambda k\), and
\(X=e^{(C-\lambda+o(1))k}\). Let \(B(m)\) count the primes
\(vk<p\le k^J\) that divide at least one term. For each such prime,
exactly \(k\) residue classes of \(m\) are bad, and for each pair of
primes CRT gives exactly \(k^2\) bad pairs of classes. Because \(X\) is
exponential and the primes are polynomial in \(k\), the first two
moments give
\[
\mathbb E B=(\log J+o(1))k,\qquad \operatorname{Var}(B)=O(k).
\]
For a \(1-o(1)\) fraction of these actual points, \(B(m)\) has this
asymptotic size. Keep the low-prime coordinates evaluated at the point,
average the coordinates \(\lambda k<p\le vk\), and expand over all
supports on \(vk<p\le k^J\). Their signed sum is zero at these points,
while the sum of absolute support contributions is at least
\[
\exp\!\left((\log J)\log(2(1-1/v))k+o(k)\right).
\]
To see the lower bound, each bad high prime contributes a factor
\(2(1-k/p)\ge2(1-1/v)>1\), and the product of middle-prime densities is
\(e^{-o(k)}\). The zero signed sum includes the empty high support.
This observation was proposed by the analytic agent and checked
independently, but not blind-reviewed. It demonstrates large cancellation
in a subfamily, not a global bound on the distinguished triangle.

## A controlled family of nonzero modes

The analytic agent obtained the following independent partial estimate.
It is an unreviewed argument, not a bound for the entire nonzero-mode sum.
Continue with \(Q,B,L_m,c_m\) as above and let
\(\rho=\phi(Q)/Q\), \(H=(k-1)Q\). For the full CRT period
\(M=\prod_{p\le k^J}p\), take from the Fourier expansion of the aggregate
count precisely those nonzero frequencies whose reduced denominators
divide \(Q\). Their total at the distinguished translation \(A=0\) is
\[
E_{\rm small}=\frac{G(N,Q)}{\rho}\sum_{m\le B}c_m,\quad
G(N,Q)=\#\{2\le a\le N:(a,Q)=1\}-\rho(N-1).
\tag{6}
\]
To see this, average each local sieve indicator over all prime coordinates
above \(k\). In row \(m\), the resulting function of \(a\bmod Q\) is
\((c_m/\rho)\mathbf 1_{(a,Q)=1}\). Subtracting its constant mean \(c_m\)
leaves exactly the selected modes. The row runs through
\(2\le a\le N-Hm\), and \(Q\mid Hm\); the coprimality discrepancy for
this row is therefore the same \(G(N,Q)\) for every \(m\), proving (6).

Inclusion–exclusion gives \(|G(N,Q)|\le2^{\pi(k)}+1=e^{o(k)}\), while
Mertens' theorem gives \(\rho^{-1}=e^{o(k)}\). The uniform density bound
and \(B=e^{(C-1+o(1))k}\) imply
\[
|E_{\rm small}|\le
\exp\bigl((C-1-\log J+o(1))k\bigr)=o(1)
\quad\text{if }\log J>C-1.
\]
This includes the zero-mode threshold \(\log J>2C-1\). It does not
control modes whose reduced denominators contain any prime in
\((k,k^J]\), including modes mixing those primes with primes at most
\(k\); those remain the exact obstruction for this Fourier route.

The analytic agent found a second grouping which extends the controlled
range. Assume \(\log J>C\), fix \(1<\lambda<\log J-C+1\), set \(z=\lambda k\) and
\(U=\prod_{p\le z}p\), and sum all nonzero modes whose reduced
denominators divide \(U\). In row \(m\), averaging the other prime
coordinates gives the indicator for avoiding primes at most \(z\), times
the product of the local densities above \(z\). Its incomplete-period
discrepancy is at most the number of allowed residues in one period. Thus
the total contribution of these modes has absolute value at most
\[
U\sum_{m\le B}c_m
\le\exp\bigl((\lambda+C-1-\log J+o(1))k\bigr)=o(1).
\tag{7}
\]
This groups the modes before taking an absolute value. When
\(\log J>2C-1\), one can choose \(\lambda>C\); the controlled period
can therefore be larger than \(N\).

One can also group by **Fourier support**, irrespective of the size of
the primes. Let \(S\) be a nonempty set of primes at most \(k^J\), and let
\(E_m(S)\) be the contribution from frequencies with exactly those local
nonzero coordinates. Averaging all other coordinates shows that the
nonconstant contribution with support contained in \(T\) is at most
\(c_m\prod_{p\in T}p\) in absolute value. Möbius inversion over subsets
then gives
\[
|E_m(S)|\le c_m\prod_{p\in S}(1+p).
\tag{8}
\]
Put \(K=\log J-C+1>0\), choose \(0<\delta<K/(2J-1)\), and take
\(t=\lfloor\delta k/\log k\rfloor\). With \(y=k^J\), the elementary
symmetric-sum bound and \(\sum_{p\le y}(1+p)\le2y^2\) give, for large
\(k\),
\[
\sum_{1\le|S|\le t}\prod_{p\in S}(1+p)
\le(t+1)\left(\frac{2ey^2}{t}\right)^t.
\]
Summing (8) over those supports and all rows therefore gives a bound of
\[
\exp\bigl(-(K-(2J-1)\delta+o(1))k\bigr)=o(1).
\tag{9}
\]
The remaining uncontrolled frequencies therefore have support on more
than \(\delta k/\log k\) distinct sieve primes and include at least one
prime above \(\lambda k\): subtract the two controlled families and add
back their intersection, which is also bounded by the absolute
sparse-support sum. Equations (7)–(9) have not yet received blind review
and do not exclude a survivor.

There is also a denominator-based bound, independent of the prime sizes
and support cardinality. For fixed \(0<\kappa<K/2\), let
\(R=e^{\kappa k}\). The full sieve period is squarefree, so a reduced
denominator \(q\le R\) corresponds to one support \(S\). From (8), and
after dropping the restriction \(p\le y\),
\[
\begin{aligned}
\sum_{q\le R}\prod_{p\mid q}(1+p)
&\le\sum_{q\le R}q\sum_{d\mid q}\frac{\mu^2(d)}d \\
&\le\sum_{d\le R}\sum_{j\le R/d}j
\le\zeta(2)R^2.
\end{aligned}
\]
Consequently all nonzero modes of reduced denominator at most \(R\)
contribute at most
\[
\zeta(2)R^2\sum_{m\le B}c_m
=\exp\bigl(-(K-2\kappa+o(1))k\bigr)=o(1).
\tag{10}
\]
This is another deduction by the analytic agent, also awaiting blind
review. Intersections with the earlier controlled families have the same
absolute support-sum bound, so the outstanding modes may additionally be
restricted to reduced denominators greater than \(e^{\kappa k}\).

## Sharper row-dependent support bound

The structural agent sharpened (8), and the analytic agent checked this
argument non-blind. For row \(m\) let \(b_{m,p}\) be the number of
forbidden residues modulo \(p\), so \(b_{m,p}=1\) when \(p\mid Qm\)
and \(b_{m,p}=k\) otherwise. Put \(\rho_{m,p}=1-b_{m,p}/p\), and let
\(f_{m,p}\) be the local good-residue indicator. For a nonempty support
\(S\), the exact-support projection is
\[
h_{m,S}(a)=c_m\prod_{p\in S}
 \frac{f_{m,p}(a)-\rho_{m,p}}{\rho_{m,p}}.
\]
It has mean zero over \(q_S=\prod_{p\in S}p\), and CRT gives
\[
\sum_{a\bmod q_S}|h_{m,S}(a)|
=c_m\prod_{p\in S}2b_{m,p}.
\]
The identity for each prime follows by summing separately over the
\(b_{m,p}\) bad and \(p-b_{m,p}\) good residues. A real mean-zero
periodic function has an interval sum bounded by half its full-period
absolute sum, by removing complete periods and comparing a remainder with
its complement. Hence
\[
|E_m(S)|\le\frac{c_m}{2}\prod_{p\in S}2b_{m,p}
\le\frac{c_m}{2}(2k)^{|S|}.
\tag{11}
\]
The elementary-symmetric bound now controls all supports of size at most
\(\lfloor\delta k/\log k\rfloor\) for every fixed \(0<\delta<K/J\),
improving the range in (9): the logarithm of their combinatorial cost is
at most \((J\delta+o(1))k\).

More strongly, set \(D_m=\{p\le y:p\mid Qm\}\). Uniformly in
\(m\le B\), \(|D_m|=O_C(k/\log k)\), so
\(3^{|D_m|}=e^{o(k)}\). In (11), arbitrary choices of the primes in
\(D_m\) cost at most this factor, since each has \(b_{m,p}=1\). Summing
over all such choices and at most \(\lfloor\delta k/\log k\rfloor\)
additional primes yields the aggregate bound
\[
\exp\bigl(-(K-J\delta+o(1))k\bigr)=o(1),
\qquad 0<\delta<K/J.
\tag{12}
\]
This is a **row-dependent** grouping: after removing it, the uncontrolled
part of each row is supported on more than \(\delta k/\log k\) primes
that do not divide \(Qm\). Equations (11)–(12) await blind review, and
the possibility of cancellation or growth in the remaining grouped modes
is still the mathematical obstacle.

## A high-support tail bound

The structural agent proposed a high-support estimate, which the analytic
agent independently reconstructed and sharpened. It concerns actual,
untranslated starts \(a\) in the triangle; it is not a bound uniform
under arbitrary CRT translations. Fix \(\lambda>1\) and \(A>C/2\). For
each row and actual start, the product of the \(k\) progression terms is
at most \(N^k\). For each fixed \(\varepsilon>0\), there are only
\(o(k^2/\log k)\) primes below \(k^{2-\varepsilon}\); every larger
prime contributes at least \((2-\varepsilon)\log k\) to the logarithm
of the product. Letting \(\varepsilon\) be arbitrarily small shows that
at most
\[
(C/2+o(1))\frac{k^2}{\log k}
\]
primes above \(\lambda k\) divide that product, uniformly over the actual
triangle. Call these primes bad. For a good prime above \(\lambda k\),
the absolute centered local factor in (11) is at most \(k/(p-k)\), and
the sum of these bounds over \(\lambda k<p\le y\) is
\(O_{J,\lambda}(k)\) by Mertens' theorem.

Choose a support containing at least \(A k^2/\log k\) primes above
\(\lambda k\). It must contain at least
\(r=(A-C/2-o(1))k^2/\log k\) good high primes. Summing absolute values
of the **exact-support projections**, the bad high primes cost at most
\(\exp(O(k^2/\log k))\); arbitrary low-prime choices cost at most
\(\exp(O_\lambda(k))\). If \(W=O_{J,\lambda}(k)\) is the sum of good
high-prime weights, their elementary-symmetric tail is at most
\(e^W(eW/r)^r=\exp(-(A-C/2+o(1))k^2)\). Multiplying by the number of
actual row/start pairs, which is at most \(NB=e^{O_C(k)}\), still gives
\[
\sum_{\substack{m,a,S:\;|S\cap(\lambda k,y]|\ge A k^2/\log k}}
 |h_{m,S}(a)|
\le\exp\bigl(-(A-C/2+o(1))k^2\bigr)=o(1).
\tag{13}
\]
This bound retains the cancellation within each exact-support projection;
it does not take absolute values of the individual Fourier frequencies.
It is not yet blind-reviewed. Together with (12), it leaves an intermediate
support range rather than resolving the remaining signed sum.

The structural agent checked that the coefficient \(C/2\) in the
bad-prime count is sharp if one uses only term height, roughness and
pairwise coprimality, without the arithmetic-progression relation. For
fixed \(0<\varepsilon<C/4\), choose enough distinct primes in
\((k^2,A k^2]\) for a suitable fixed \(A>1\), partition them into \(k\)
groups of \(\lfloor(C/2-\varepsilon)k/\log k\rfloor\) primes, and
take their group products. By the prime number theorem these groups exist;
their products are pairwise coprime and \(k\)-rough, lie between
\(\sqrt N\) and \(N\) for large \(k\), and together have
\((C/2-\varepsilon+o(1))k^2/\log k\) distinct prime factors. These
integers are not asserted to form an arithmetic progression. Thus any
improvement of this count must use additional structure.

The separate postdoc in research run `078ea9519ae04a46` correctly left the
remainder blocked, but its response does not refute (13): the frozen task
brief described the tail only in outline, and the report objected to
inferring that individual Fourier coefficients vanish. The argument above
does not make that inference; it sums the coefficients of each exact
support first and then bounds the resulting local product. Two agents
independently checked this distinction. The report also used a Taylor
estimate outside its valid range near \(p=k\): for \(k=p-1\),
\(\log(1-k/p)+k/p=-\log p+(p-1)/p\), not \(O((k/p)^2)\). Likewise,
its claimed bound \(O(k\sum_{p\mid m}1/p)\) misses a correction of
\(\log(p-1)\) when \(m=p=k+1\). The separate dyadic
Brun–Titchmarsh estimate above is intended to handle this range.
Finally, an infinite family of \(k^J\)-rough survivors could consist of
composites; such a family alone would not disprove Erdős 200. These errors
do not supply a bound for the unresolved signed remainder.

## Where a survivor's support mass lies

The analytic agent identified an exact distribution behind the remaining
band. At any sifted survivor, every local indicator \(f_{m,p}(a)=1\), so
the exact-support terms in (11) become
\[
h_{m,S}(a)=\prod_{p\in S}\beta_{m,p}
             \prod_{p\notin S}(1-\beta_{m,p}),
\qquad \beta_{m,p}=b_{m,p}/p.
\]
They are nonnegative and sum to one: they are the probabilities of an
independent Bernoulli random support. Uniformly for \(m\le B\), its
expected size is \((\log J+o(1))k\). Indeed, Mertens gives this for the
primes \(k<p\le k^J\); changing the local factor at primes dividing
\(m\) affects the sum by \(O_C(k/\log k)\), and primes at most \(k\)
contribute \(o(k)\). Chernoff's inequality therefore shows that, for
every fixed \(\varepsilon>0\), all but \(e^{-\Omega_{J,\varepsilon}(k)}\)
of the support mass lies between \((\log J-\varepsilon)k\) and
\((\log J+\varepsilon)k\). The same statement holds when only primes
above a fixed \(\lambda k\) that do not divide \(Qm\) are counted, since
the discarded coordinates number \(O_{C,\lambda}(k/\log k)\).

There is also an exact identity away from survivors. Let \(\mathcal B\)
be the set of bad sieve primes at a fixed row and start, and set
\(H(z)=\sum_S h_{m,S}(a)z^{|S|}\). Then
\[
H(z)=(1-z)^{|\mathcal B|}
 \prod_{p\in\mathcal B}\rho_{m,p}
 \prod_{p\notin\mathcal B}(\rho_{m,p}+\beta_{m,p}z).
\]
A nonsurvivor therefore has a zero at \(z=1\) of order at least its
number of bad primes. This records signed cancellation across support
sizes, but a pointwise survivor statement cannot be summed over the
exponentially many candidates without a separate uniform aggregate
estimate. Neither observation proves that a survivor exists or is absent;
both await blind review.

The restriction \(Q\mid d\) is part of this finite sieve model. A prime progression has every prime below \(k\) dividing its difference; if \(k\) itself is prime, \(k\nmid d\) can occur only in the boundary case \(a=k\). This note neither disposes of that boundary case directly nor establishes any prime-progression exclusion.
