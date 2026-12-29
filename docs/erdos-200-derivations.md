# Five calculations for long progressions of primes

**Unsolved.** Let \(A(N)\) be the largest length of an increasing
arithmetic progression of primes at most \(N\). The question is whether
\(A(N)=o(\log N)\). The results below justify intermediate tests. No
test below has been shown to exclude every possible progression.

All logs are natural. Write \(L=\log k,\ \ell=\log L,\ Q=\prod_{p\le k}p\)
and \(X=(k-1)Q\). All prime products and sums use primes \(p\).
We use the prime number theorem and Mertens' estimates.

## 1. From random boxes to entropy

Put \(U=\sqrt{2L}\). For \(k<p\le ke^U\) take independent labels \(A_p\)
in the symmetric integer representatives modulo \(p\), with
\[
 \Pr(A_p=0)=1-k/p,\qquad
 \Pr(A_p=h)=\frac{\sin^2(\pi kh/p)}{p(p-k)\sin^2(\pi h/p)}
 \quad(h\ne0).
\]
These are the normalized squared Fourier coefficients of the indicator
of the complement of \(k\) consecutive residues. Put
\(Y_U=\sum A_p p^{-1}\bmod Q\), using those representatives.

In the band \(ke^{U/2}<p\le ke^U\) put \(m_p=\lfloor p/(2k)\rfloor\).
For \(1\le |h|\le m_p\), the inequalities
\(\sin x\ge2x/\pi\) on \([0,\pi/2]\) and \(\sin x\le x\) for \(x\ge0\)
give mass at least \(4(k/p)^2/\pi^2\) per label. The zero label has
still more mass. Since \(2m_p+1\sim p/k\) uniformly and \(4/\pi^2>1/3\),
each law contains the uniform law on \([-m_p,m_p]\cap\mathbb Z\) with
mixture weight \(k/(3p)\). Subtract that subprobability and normalize
the remainder. Make these mixture choices independently and let \(J\)
index the selected uniform components.

Write \(B=\prod_{p\in J}([-m_p,m_p]\cap\mathbb Z)\), \(V=|B|\),
\(\phi(h)=\sum_{p\in J}h_p p^{-1}\bmod Q\), \(R=\phi(B)\), and
\(N=|\ker\phi\cap(B-B)|\). With \(J\) fixed, let \(S\) be the image
of a uniform point of \(B\). A fiber in \(B\) has at most \(N\) points
by subtraction of one member. Conversely, add all \(N\) relations to
one representative of each image. These \(|R|N\) points are distinct
and lie in \(B+B-B\), of size at most \(3^{|J|}V\). Therefore
\[
 \log(V/N)\le\mathcal H(S)\le\log|R|
                  \le\log(V/N)+|J|\log3 .
\]
Conditioning on \(J\) and all unselected labels only translates \(S\)
for each realization. Hence
\(\mathcal H(Y_U)\ge\mathbb E\log|R|-(\log3)\mathbb E|J|\).

Partial summation gives
\[
 \mathbb E|J|\sim \frac{kU}{6L},\qquad
 \mathbb E\log V=\frac{k}{3}\int_{U/2}^U\frac{t\,dt}{L+t}+o(k)
                   =(1/4+o(1))k .
\]
Indeed \(\log(2m_p+1)=\log(p/k)+o(1)\) uniformly and Mertens' reciprocal
sum has error \(O(1/L)\) on this band. The variances are at most
\(\mathbb E|J|\) and \(O(U^2\mathbb E|J|)\), respectively. Thus both
quantities concentrate on their stated scales. An image of size \(e^{ck}\)
or larger with probability at least \(\eta>0\) gives
\(\mathcal H(Y_U)\ge(c\eta-o(1))k\).

The elementary injectivity argument only uses a small part of the box.
With probability tending to one we may retain \(\lfloor k/(2L)\rfloor\)
selected primes. Their product \(D\) is below \(Q/k^3\). A difference
of two sums on those primes gives an integer \(\sum h_pD/p\) of
absolute value at most \(D|J'|/k<Q\), where \(J'\) is the retained
set and \(|h_p|\le2m_p\). If it vanishes modulo \(Q\), it is zero.
Reduction modulo each retained prime forces \(h_p=0\). This proves
\(\log|R|\gg k/\sqrt L\). Any such product constraint allows only
\(O(k/L)\) digits of log size \(O(\sqrt L)\). Also
\(\Pr(J=\varnothing)=\prod(1-k/(3p))=\exp(-\Theta(k/\sqrt L))\)
over the sampling band, so averaging the collision probability without
conditioning loses the desired exponential scale.

**Conditional consequence.** Use the following Fourier transfer as a
supplied premise for the same law extended to \(U'=a\sqrt L\).
If the full label entropy minus the residue entropy is at most
\((2-\delta)k\) for fixed \(\delta>0\), then at height \(\lfloor e^{3k}\rfloor\)
there is a start in \((H/4,H/2]\) and a step divisible by \(Q\)
in \([1,H/(2k)]\), coprime to the start, giving \(k\) terms with
no prime divisor through \(ke^{U'}\), where \(H=\lfloor e^{3k}\rfloor\).
The full entropy
is \(a^2k+O_a(k/\sqrt L)\). Adding independent summands cannot decrease
residue entropy, by conditioning on the new summands. Thus the box
estimate would work for every fixed \(2<a^2<2+c\eta\), with \(a>0\).
The transfer and entropy asymptotic are inputs here. Neither a fixed
power gain nor primality follows.

## 2. A square at one fixed step

Let \(H=\lfloor e^{Ck}\rfloor\) with \(C>1\) fixed. Consider
\(Q\mid d,\ 0<(k-1)d\le H/2\) and \(n\in J_d=(\sqrt H,H-(k-1)d]\cap\mathbb Z\).
The original question is equivalent to eventual absence of all-prime
starts for every such \(C\), uniformly in \(d\).

In fact in any \(t\)-term prime progression the first term \(a\) is at
least \(t\), since otherwise the term of index \(a\) is composite.
Every prime **strictly** below \(t\) divides the step, by examining the
first \(p\) terms. This gives \(A(N)\le(1+o(1))\log N\).
If little-o fails, take progressions of length \(t\ge\epsilon\log N\)
with last term \(M\le N\) and \(N\to\infty\). Retain the last
\(k=\lfloor t/2\rfloor\) terms. On a subsequence \(\log M/k\to c\)
with \(2\le c\le2/\epsilon\). Choose \(c<C<2c\). The retained terms
lie above \(M/2>\sqrt H\) and below \(H/2\), and \(Q\mid d\).
Conversely one fixed \(C\) with survivors at unbounded \(k\) gives
\(\limsup A(N)/\log N\ge1/C\).

For \(A=2e^{C+1}\), use primes \(k^2<p\le k^A,\ p\nmid d\).
Let \(I_p\) indicate a hit among \(n+id,\ 0\le i<k\), and write
\(g_p=(k-pI_p)/(p-k),\ \beta_p=k/(p-k)\). For \(r=\lfloor Ck\rfloor\)
let \(F\) be the sum of \(\prod_{p\in D}g_p\) over \(|D|\le r\), and
\(G\) its value on the all-miss pattern. Under independent uniform
residues the factors have mean zero and second moment \(\beta_p\).
Thus the complete-period mean of \(F^2\) is \(G\).

Write \(M_1=\sum\beta_p=(C+1+o(1))k\). This follows from the prime
reciprocal sum, since \(k^2\sum_{p>k^2}p^{-2}=O(1)\) and at most
\(O_C(k/L)\) primes above \(k^2\) divide \(d\). For the elementary
symmetric functions,
\[
 \frac{(M_1-r\max\beta_p)^r}{r!}\le e_r(\beta)\le G
 \le\sum_{j=0}^r\frac{M_1^j}{j!}\le(r+1)\frac{M_1^r}{r!}.
\]
The lower bound orders the choices without replacement. Since
\(\max\beta_p=O(1/k)\), Stirling gives
\[
 \log G=\big(C+C\log(1+1/C)+o(1)\big)k.
\]
Consequently \(HG=o(G^2)\). A single all-prime start contributes
\(G^2\) even after restricting to starts coprime to \(d\) which avoid
primes through \(k^2\). Indeed a common divisor of the start and step
would divide all the distinct primes and \(k^A<\sqrt H\) eventually.
This calculation gives no sign bound for the discrepancy on the
screened interval. A translated interval containing an avoiding residue
already costs \(G^2\) by the Chinese remainder theorem.

## 3. How far a missed interval can be constructed

Fix one of the eleven intervals
\(J_i=[(0.15+0.1i)X,(0.95+0.1i)X]\), \(0\le i\le10\).
For units \(1\le r<Q\) let \(T_i(r)=\{t\in\mathbb Z:r+tQ\in J_i\}\).
Put \(c=4/5\). The following construction concerns a single prescribed
interval and makes no primality claim about its representatives.

**Claim.** Fix \(1<a<2\) and \(b>a\) with
\[
                         2c\log(b/a)<2-a .
\]
Fix a cell \(j/20<r/Q<(j+1)/20\), \(0\le j<20\). Prescribe any residues
modulo \(E=\prod_{k<p\le ak}p\) that miss this interval in this cell.
There are \(\exp((2-a+o(1))k)\) units in the cell with these residues
and no hit through \(bk\). In particular one can take \(a=8/5\) and
any fixed \(8/5<b<(8/5)e^{1/4}\). With \(a=7/4\), any particular
earlier missed pattern extends up to every fixed \(b<(7/4)e^{5/32}\)
above \(7/4\).

**Proof.** The endpoints defining \(T_i(r)\) change only at multiples
of \(1/20\) in \(r/Q\). No unit lies on a boundary once \(Q>20\).
Within the cell the number of shifts is \(h=ck+O(1)<p\) for every
\(p>k\), so avoiding residues exist separately at each early prime.

On \(ak<p\le bk\) let \(x_p\) indicate a hit, \(q_p=h/p\), and use
independent Bernoulli variables of means \(q_p\) to compute the reference
mean \(\mathbb E_*\). Write \(\mu=\sum q_p=(c\log(b/a)+o(1))k/L\) by
the prime number theorem on fixed ratio intervals. Choose a fixed
\(v\) strictly between \(c\log(b/a)\) and \((2-a)/2\).
Set \(s=\lfloor vk/L\rfloor,\ W=\sum x_p,\ \Delta=\prod(1-q_p)\) and
\[
 f_p=\frac{q_p-x_p}{1-q_p},\qquad
 F=\sum_{|D|\le s}\prod_{p\in D} f_p,\qquad Z=F(0).
\]
Then \((1-W)F^2\le Z^2\mathbf1_{\{W=0\}}\). Orthogonality gives
\(\mathbb E_*F^2=Z=\Delta^{-1}\Pr_*(W\le s)\).
When \(x_p=1\), the terms with and without \(p\) cancel in pairs except
for size \(s\) subsets omitting \(p\). Squaring and averaging these
remaining terms gives
\[
 \mathbb E_*WF^2=\sum_p q_p
 \prod_{l\ne p}(1-q_l)^{-1}\Pr_*(W-x_p=s)
 \le\mu\Delta^{-1}\Pr_*(W\ge s).
\]
A Chernoff bound gives \(\Pr_*(W\ge s)\le e^{-\Omega(k/L)}\).
Hence \(\mathbb E_*[(1-W)F^2]=(1+o(1))\Delta^{-1}\).

To transfer the mean, denote the cell length by \(Q/20\).
For a monomial \(\prod_{p\in D}x_p\), inclusion-exclusion for
\((r,Q)=1\) and CRT in the prescribed class give the sum
\[
 \frac{\varphi(Q)}{20E}\prod_{p\in D}q_p
      +O(2^{\pi(k)}h^{|D|}).
\]
Indeed each divisor of \(Q\) and each of the \(h^{|D|}\) choices of
hit residues impose one class. After \(x_p^2=x_p\), the polynomial
\((1-W)F^2\) has degree at most \(2s+1\) and absolute coefficient sum
\(\exp(O_{a,b}(k/L))\). There are \(O_{a,b}(k/L)\) primes, each linear
factor has bounded coefficient sum, and reduction only decreases that
norm. The total error is at most \(\exp((2v+o(1))k)\), while
\(\varphi(Q)/(20E)=\exp((2-a+o(1))k)\). Division by \(Z^2=\exp(o(k))\)
gives the claimed lower bound. Counting the prescribed class alone gives
the upper bound. The same proof allows extra prescriptions at primes
above \(bk\) of log product \((\sigma+o(1))k\) if \(2v<2-a-\sigma\), with count
exponent \(2-a-\sigma\).

## 4. A common bound for the number of exceptions

Here is the multiband estimate used in comparing the questions. Let
\(H=\exp((C+o(1))k)\) be an integer, \(C>0\) fixed, and consider any
interval of \(H\) consecutive integers \(n\). Take \(h\asymp k\)
consecutive shifts \(i\) and an integer \(1\le d\le\exp(O(k))\).
The number of \(n\) for which all \(n+id\) avoid every prime
\(k<p\le k\exp(2L/\ell)\) with \(p\nmid d\) is at most
\[
 H\exp\left[-\left(\frac{C}{8\log2}-o(1)\right)
                          \frac{k\ell^2}{L}\right].                 \tag{1}
\]
The estimate is uniform for fixed comparison constants.
This also gives the stated bound for the union of missed intervals in
P11. Use \(H=Q,d=Q\) and the common shifts
\(\lceil (0.15+0.1i)(k-1)\rceil\le t\le
 \lfloor(0.95+0.1i)(k-1)-1\rfloor\) for each interval. Divide by
\(\varphi(Q)\) instead of \(Q\) at a cost \(O(L)\) in the ratio and
take the union over eleven indices. For prime starts in §2 one can
enlarge the range of summation to \(1\le n\le H\) in the moment bound.

**Proof.** Fix \(0<\alpha<1,\ b>2+\alpha,\ 0<\xi<1\). Use bands
\(ke^{u_j}<p\le ke^{(1+\alpha)u_j}\), \(u_j=\ell^4 b^j\le L/\ell\),
\(j\ge0\), omitting divisors of \(d\). Call their number \(J=O_b(\ell)\)
and the largest allowed prime \(P_*\). Translate the shift indices to
start at zero. Set \(m=\lfloor(h+1)/2\rfloor\) and
\[
 K_p(n)=\sum_{i=0}^{2m-2}(1-|i-m+1|/m)\mathbf1_{p\mid n+id},
 \quad X_p=K_p-m/p,\quad
 \mu_j=\sum_{p\text{ in band }j}m/p,\quad Y_j=\sum_{p\text{ in band }j}X_p/\mu_j .
\]
We have \(\mu_j\asymp ku_j/L\) uniformly by Mertens' estimate.
The omitted primes cost \(O((k/L)e^{-u_j})\) in \(\mu_j\).
For \(q=2\lfloor(1-\xi)Ck/(4L)\rfloor\), the nonnegative product
\(\prod_jY_j^q\) is one at every avoiding point.

Use normalized Fourier coefficients modulo each prime. The absolute
coefficients of \(K_p\) are
\(\left|\sum_{a=0}^{m-1}e^{2\pi i a d t/p}\right|^2/(mp)\)
at frequency \(t/p\). They sum to one and are at most \(m/p\).
After centering and taking any positive integral power the same upper
bounds follow by convolution. Also \(|X_p|\le1\) and
\(\mathbb E X_p^2\le m/p\).

The constant coefficient is a product of independent centered moments
by CRT. For \(|t|\le1\) the exponential moment of \(\sum X_p\) in one
band is at most \(\exp(2t^2\mu_j)\) by the exponential series. Using
both signs with \(t=\sqrt{q/\mu_j}\) bounds the constant term by
\(\prod_j(O(q/\mu_j))^{q/2}\). Its log is at most
\[
 -\frac q2\sum_j\log u_j+O(qJ)
 =-\left(\frac{(1-\xi)C}{8\log b}+o(1)\right)k\ell^2/L .
\]

For the interval error label a frequency by its nonzero prime coordinates
\(t_p/p\). There are at most \(q\) in each band. For a fixed support
the absolute coefficient is bounded by \(\exp(O(qJ))\prod_p B_p(t_p)\)
over its nonzero coordinates, with
\(\sum_t B_p(t)\le2,\ \max_t B_p(t)\le2m/p\).
Indeed take \(x=q/\mu_j\) and
\(B_p(t)=\sum_{a\ge1}x^a|\widehat{X_p^a}(t)|/a!\).
Extract degree \(q\) in the exponential generating function in each
band and bound the absolute series at \(x\). The prefactor
\(q!/(\mu_j x)^q\le1\). Zero coordinates cost at most
\(\prod_p(1+(m/p)(e^x-1-x))\le\exp(O(q))\) in a band since the
first centered moment vanishes.

For \(s\le q\) coordinates in a band, summing over primes and labels
costs at most \(\exp((1+\alpha)su_j+O(q\ell))\), by
\(\binom{N}{s}\le(eN/s)^s\). There are at most \((q+1)^J\) count vectors.
If the total nonzero support size is at most \(q\), the interval mean
of a nonconstant character is \(O(P_*^q/H)\) by the geometric sum.
The combined coefficient cost here is \(\exp(o(k))\) since
\(qu_{\max}=o(k)\). This part is exponentially small.

Otherwise order the support by decreasing band parameter
\(U_1,\ldots,U_s\). Fix the counts and everything after the first
\(q\) coordinates. Varying the first \(q\) gives distinct fractions
modulo one before the common translation, with denominators at most
\(P_*^q\). They are separated by \(P_*^{-2q}\). The sum of their
normalized interval bounds \(\min(1,1/(2H\|\gamma\|))\) after translation
is \(O(1+P_*^{2q}\log H/H)=O(1)\), by ordering distances to zero.
Use the maximum coefficient bounds for these \(q\), and the preceding
summed bounds on the rest. The logarithmic cost is at most
\[
 -\sum_{i\le q}U_i+(1+\alpha)\sum_{i>q}U_i
   +O(qJ\ell+J\log(q+1)).
\]
Since \(U_{i+q}\le U_i/b\) where defined, this is
\(\le -c_0 q\ell^4+O(q\ell^2)\) for a fixed \(c_0>0\).
Both errors are negligible. For these fixed bands we get coefficient
\((1-\xi)C/(8\log b)\). Every band lies in the stated common range.
Taking fixed \(\xi,\alpha\) arbitrarily small and \(b\) arbitrarily
close to two in that common bound proves (1).

## 5. Two tests for exceptional starts

**Endpoint window.** For fixed \(1/2<\theta<1\) set
\(B(M)=\lfloor(M-\lfloor M^\theta\rfloor-1)/X\rfloor\).
For prime \(M\le e^{Ck}\) and \(1\le m\le B(M)\), a progression ending
at \(M\) with step \(Qm\) has all its earlier terms above \(M^\theta\).
It fails to be all prime exactly when some \(M-jQm\), \(1\le j<k\),
has a prime factor in \((k,\sqrt{M-Qm}]\). Every earlier term is
coprime to \(Q\) and greater than \(\sqrt M\). Exclusion for every such
\(M,m\) and every fixed \(C>1\) is equivalent to the original question.
Indeed the last half in §2 lies above \(M/2>M^\theta\), and conversely
an unbounded counterfamily gives \(A(M)\ge k\ge(\log M)/C\).

Now take **integer** \(M\) coprime to \(Q\). When \(B(M)=1\),
\(X<M\le2X+M^\theta\), hence \(M=O(X)\) and
\(M^\theta=o(Q)\). For \(M=r+tQ\), \(1\le r<Q\), this puts
\(t\in[k-1,2k-2]\). The function \(M-\lfloor M^\theta\rfloor\)
is nondecreasing on positive integers. Thus the eligible \(t\)'s
are consecutive before any primality requirement. Mark \(v\) in
\([0,2k-2]\) if a prime in \((k,k^3]\) divides \(r+vQ\).
Every window \([t-k+1,t]\) contains \(k-1\).
If that central index is unmarked, the last mark \(l\) to its left
and first \(u\) to its right leave precisely \(l+k\le t\le u-1\).
The conventions \(-1\) and \(2k-1\) at a missing mark are exact.

For the integer version, a miss through \(k^3\)
in \([1.21X,1.59X]\) contributes a fixed positive minimum weight to
the bump \(\exp(60-1/((v-6/5)(8/5-v)))\), \(v=M/X\).
Such a miss for unbounded \(k\) refutes any eventual exponentially
decaying bound for that weighted sum. An exception close to a boundary may have
exponentially small weight.

**Positions in the high prime band.** Take \(H=\lfloor e^{3k}\rfloor\),
\(d=Q,\ z=\sqrt H,\ y=z^{\exp(-16)},\ w=z^{\exp(-4)}\). In \(J_Q\)
let \(S\) consist of the starts whose terms avoid all primes through
\(y\). Let \(h_i\) count primes in \((y,w]\) dividing \(n+iQ\), and
\(b\) the number of positions with positive count. Put
\(P(h)=((h-9)^2(h-16)^2+1)/20737\) and \(m=\lfloor24k/25\rfloor\).
Average \(\prod_{i\in I}P(h_i)\) over the \(m\)-subsets of positions
and sum over \(S\). Assume this sum is at most
\(\exp(-(0.0447360+o(1))k)\). Since \(P(0)=1\), the contribution from a start with
\(b\le0.013k\) is at least \(\binom{k-b}{m}/\binom{k}{m}\).
For \(h(x)=-x\log x-(1-x)\log(1-x)\), the negative log of this ratio
divided by \(k\) is at most
\[
 h(0.96)-0.987h(0.96/0.987)+o(1)=0.044148367\ldots+o(1).
\]
This contradicts the proposed rate \(0.0447360\). The latter is rounded
down from \(-3-(24/25)\log(289/20737+7/250)\).
Only the implication is used. No estimate on the actual quartic sum
is assumed to hold. A single hit in this band is already enough to
exclude an all-prime start on this slice.
