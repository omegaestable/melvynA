# Two large signed sums in the fixed-step sieve

**Erdős 200 remains open here.** For integers \(N\ge2\), let \(L(N)\) be
the greatest \(k\) for which \(a,a+d,\ldots,a+(k-1)d\) are primes at most
\(N\), with integers \(a\ge2,d\ge1\). Is \(L(N)=o(\log N)\)?
The elementary bound remains \(L(N)\le(1+o(1))\log N\).

The earlier [grouping argument](erdos-200-grouping.md) tests a support
sum by changing coefficients at a missed start. Sol's December 27 challenge
used a congruence and an average to make a large twist with multipliers
in \(\{-1,0,1\}\). The host changes the congruence to avoid just the primes
with \(v_p>1/2\), then uses only signs on the full product. This gives an
obstruction even when each absolute value is taken **after** summing an
entire parity class. No novelty is claimed.

## Statement

Fix \(C>1\), let \(k\to\infty\) through integers, and put
\(H=\lfloor e^{Ck}\rfloor,\ z=\sqrt H,\ W=k\log k\). Take any positive
step \(d\) divisible by all primes through \(k\), with \((k-1)d\le H/2\).
Write \(J=(z,H-(k-1)d]\cap\mathbb Z\), and \(P=\{p\le z:p\text{ prime}\}\).
Let \(S(n)\) consist of the primes in \(P\) dividing at least one of
\(n+jd,\ 0\le j<k\). Set
\[
 v_p=\begin{cases}1/p&p\mid d,\\ k/p&p\nmid d,\end{cases}
 \quad g_p(n)=\frac{v_p-\mathbf1_{p\in S(n)}}{1-v_p},
 \quad\delta=\prod_{p\in P}(1-v_p),\qquad
 c_D=\delta\sum_{n\in J}\prod_{p\mid D}g_p(n)
\]
for squarefree products \(D\) supported on \(P\), including 1. Thus
\(c_D=H\delta U_D\) in the [rare-start estimate](erdos-200-sparse-hits.md).
Let \(\mathcal R\) be any retained set of these products with
\(\sum_{D\notin\mathcal R}|c_D|\le1\). In particular, by (1) there, we
can retain just \(\log D>B,\ \omega(D)>r\) for any fixed slack \(s>0\).

There is a start \(n_0\in J\) such that, with \(T=S(n_0)\), the sums
\[
 E=\sum_{\substack{D\in\mathcal R\\\#\{p\in T:p\mid D\}\ {\rm even}}}c_D,
 \qquad
 O=\sum_{\substack{D\in\mathcal R\\\#\{p\in T:p\mid D\}\ {\rm odd}}}c_D
\]
satisfy, uniformly in \(d\) and \(\mathcal R\),
\[
 \min(E,-O)\ \ge\ \exp((\log 2-o(1))W),\qquad |E+O|\le H+1 .
\]
The same \(T\) works for all the permitted deletions at that step.

## Proof

First avoid every prime with \(v_p>1/2\). These primes lie in
\((k,2k)\) and do not divide \(d\). Each excludes just \(k<p\)
residues. Choose one allowed residue for each. The Chinese remainder
theorem gives a class modulo their product \(R\) (use \(R=1\) for an
empty set). By the prime number theorem,
\(\log R\le\vartheta(2k)-\vartheta(k)\le(1+o(1))k\).
The number \(M\) of starts in this class in \(J\) is at least
\(\exp((C-1-o(1))k)\) since \(|J|\ge H/2-z-1\).

Average the number of hits at \(k^3<p\le x=\exp(k/\log k)\) over these
starts, ignoring primes dividing \(d\). Eventually \(x<z\). For each such
prime the class runs through \(M\) consecutive indices of a progression
with invertible step \(R\bmod p\), and there are \(k\) hit residues.
The average is therefore
\[
 k\sum_{\substack{k^3<p\le x\\p\nmid d}}\frac1p+O(kx/M)
 =(1+o(1))W.
\]
Indeed \(\log\log x-\log\log(k^3)=\log k-2\log\log k-\log 3\)
in Mertens' reciprocal prime sum. The \(O_C(k)\) prime divisors of \(d\)
omit at most \(O_C(k/k^3)\) from the reciprocal sum, and \(x=e^{o(k)}\).
Choose \(n_0\) attaining at least the average. Then \(|T|\ge(1-o(1))W\)
and \(v_p\le1/2\) on \(T\).

Also \(\sum_{p\in T}v_p=O_C(k)\). For primes through \(k\) use Mertens,
and up to \(k^3\) above \(k\) use \(k\sum_{k<p\le k^3}1/p=O(k)\).
For larger primes use \(v_p\le k^{-2}\) and
\(|T|\log 2\le\log\prod_{j=0}^{k-1}(n_0+jd)\le Ck^2\).
Consequently \(\prod_{p\in T}(1-v_p)\ge e^{-O_C(k)}\).

Put \(\epsilon_p=-1\) on \(T\) and \(+1\) elsewhere. For every start,
\(1+\epsilon_p g_p(n)\ge0\), since \(g_p(n)\) is either \(-1\) or
\(v_p/(1-v_p)\), the latter at most 1 on \(T\). Expanding the full sum
and keeping just the \(n_0\) term gives
\[
 \sum_D c_D\prod_{p\mid D}\epsilon_p
 =\delta\sum_{n\in J}\prod_{p\in P}(1+\epsilon_p g_p(n))
 \ge 2^{|T|}\prod_{p\in T}(1-v_p)
 \ge \exp((\log2-o(1))W).
\]
The full sum with all signs positive equals the number of starts with
no hits, between 0 and \(H\). Deletion costs at most 1 in either sum,
giving the claimed bound on \(E+O\) and the exponential lower bound on
\(E-O\). Now \(2\min(E,-O)=E-O-|E+O|\) and \(\log H=o(W)\).

## Consequence for the next attempt

For the rare-start cutoffs, the target is the upper bound \(E+O\le1/2\).
There is already cancellation to relative scale at most
\(\exp(-(\log 2-o(1))W)\) by the trivial count above. It still permits
exponentially many starts. An estimate on each parity class separately
by absolute magnitude cannot reach the target. A proposed uniform bound
that survives arbitrary prime-by-prime changes of sign fails on this
explicit choice of signs. This says nothing against methods using the
original signs, and gives no prime progression. The test concerns the
exact fixed-step product only.
