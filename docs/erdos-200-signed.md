# Erdős 200 · a uniform test on starts

**Unsolved.** The [original question](https://www.erdosproblems.com/200) asks
whether the maximum prime progression length is \(o(\log N)\). The best global
bound justified here remains [\(L(N)\le(1+o(1))\log N\)](erdos-200-target.md).
The [square-root cutoff](#exact-prime-test) gives a signed estimate equivalent
to the prime question. A polynomial cutoff gives a different, stronger
rough-integer test. Both use the same elementary period calculation. Neither
assumes a polynomial approximation or endpoint distribution.

## One interval per step

Fix \(C>1\), then take \(H=\lfloor\exp(Ck)\rfloor\) and
\(Q=\prod_{p\le k}p\). Choose the cutoff \(z\) below. Take **every** positive step \(d\)
divisible by \(Q\) with \((k-1)d\le H/2\). Set
\[
 J_d=\{n\in\mathbb Z:z<n\le H-(k-1)d\}.
\]
Write \(R_d\) for the number of \(n\in J_d\) for which none of the \(k\)
terms \(n+jd\), \(0\le j<k\), has a prime divisor at most \(z\).

## Exact expansion and uniform normalization

For primes \(p\le z\), let \(I_p(n)\) indicate a hit on at least one of
the terms. Its mean over a period is \(v_p=1/p\) for \(p\mid d\) and
\(v_p=k/p\) otherwise. In the second case \(p>k\), giving distinct forbidden
residues. Define
\[
 \delta_d=\prod_{p\le z}(1-v_p),\qquad
 g_p(n)=\frac{v_p-I_p(n)}{1-v_p},\quad
 g_D=\prod_{p\mid D}g_p,\quad U_D=H^{-1}\sum_{n\in J_d}g_D(n).
\]
Here \(D\) runs over all divisors of \(\prod_{p\le z}p\), including \(1\).
Expanding \(\prod(1+g_p)\) gives **exactly**
\[
 \frac{R_d}{H\delta_d}=\sum_D U_D .
\]
These are centered factors on starts. In the [multiplier program](erdos-200-weighted-program.md)
the variable is instead the multiplier of \(Q\) at a fixed prime endpoint.

For either cutoff, uniformly in \(d\),
\[
 \log\delta_d=-k\left(\log\frac{\log z}{\log k}+o(1)\right).
\]
Indeed primes through \(k\) cost \(O(\log k)\) in the logarithm. First use
\(k/p\) for all larger primes. For \(p>2k\) the Taylor remainder is
\(O(k^2\sum_{p>2k}p^{-2})=O(k/\log k)\) by dyadic summation and the
prime number theorem. In \((k,2k]\) there are \(r=O(k/\log k)\) primes.
Their total logarithmic cost is at most
\(\sum_{i=1}^r\log(2k/i)\le r\log(2ek/r)=o(k)\) for \(r>0\), by ordering
the distinct positive distances from \(k\). Their linear cost is \(O(r)\).
Mertens' prime reciprocal estimate gives
\(\sum_{k<p\le z}1/p=\log(\log z/\log k)+o(1)\).
Finally the number of extra prime divisors of \(d\) above \(k\) is at most
\(\log H/\log k\). Changing factors for those above \(2k\) costs at most
\(\log 2\) each. Those nearer \(k\) were already covered by the \(o(k)\)
bound. No typical-step assumption entered.

## Low products are affordable

For \(D>1\) complete periods sum to zero by CRT. Over a single prime period
\(\sum_{n\bmod p}|g_p(n)|=2pv_p\), counting hits and misses separately.
After removing whole periods, the absolute value of the remaining sum is
therefore bounded by \(D\prod_{p\mid D}2v_p\). Let
\(t=3\log\log k/\log k\). Then for either choice of \(Y\) below,
\[
 \sum_{D\le Y}\prod_{p\mid D}2v_p
 \le Y^t\prod_{p\le z}(1+2v_pp^{-t})\le Y^t\exp(o(k)).
\]
Indeed the log product is bounded by
\(2\sum_{p\le k}1/p+2k(\log k)^{-3}\sum_{k<p\le z}1/p=o(k)\).
Adding \(U_1=|J_d|/H\le1\) yields
\[
 \sum_{D\le Y}|U_D|\le 1+H^{-1}Y^{1+t}\exp(o(k)).
\]

## Exact prime test

Take \(z=\sqrt H\), \(W=k\log k\) and \(Y=\exp(W/2)\). Each term exceeds
\(\sqrt H\) and is at most \(H\), so a hit is equivalent to compositeness.
The weak inequality at the sieve limit includes a prime factor equal to
\(\sqrt H\) when \(H\) is a square. We have
\[
 \log\delta_d=-k(\log k-\log\log k+\log(C/2)+o(1)),\qquad
 \sum_{D\le Y}|U_D|\le\exp((1/2+o(1))W).
\]
One tuple contributes \(1/(H\delta_d)=\exp((1+o(1))W)\). Consequently,
for all sufficiently large \(k\), uniformly in \(d\),
\[
 R_d=0\quad\Longleftrightarrow\quad
 \boxed{\displaystyle\sum_{D>Y}U_D\le\exp(3W/4).}
\]
For the forward implication the high sum cancels the low sum. For the
reverse implication the entire upper bound is smaller than one contribution.

**Why this covers the exact question.** Suppose little-o fails. Take a
sequence of prime progressions of lengths \(r\to\infty\) with last term
\(M\le\exp(O(r))\). Keep the last \(k=\lfloor r/2\rfloor\) primes.
The first retained term exceeds \(M/2\), since the original start is
positive and \(r-k\ge(r-1)/2\). The original step is divisible by every
prime below \(r\), hence by \(Q\). The elementary bound gives
\(\log M/k\ge2-o(1)\). Pass to a subsequence on which this ratio tends
to a finite \(c\ge2\). Fix **\(c<C<2c\)**. Then \(M<H/2\) and
\(M/2>\sqrt H\) eventually. The retained tuple contributes to \(R_d\).
Choosing \(C\) arbitrarily large could lose the start condition here.
Conversely unbounded \(k\) with a survivor for one fixed \(C\) yield
\(L(H)/\log H\ge 1/C+o(1)\). Thus the boxed estimate for every fixed
\(C>1\) is equivalent to the target. The high sum is still unbounded
by this argument. Proving its required upper bound is the central problem.

The [grouping obstruction](erdos-200-grouping.md) sharpens this test.
Summing first over a fixed set of primes and then taking absolute values by
the remaining support reaches the displayed threshold exactly when the first
set of primes already excludes every start. Any proposed improvement of this
kind must explain where it uses cancellation **between** the remaining supports.
The [campaign audit](erdos-200-expert-audit.md) distinguishes this exact
identity from the weighted endpoint calculation that motivated it.

## Polynomial cutoff test

Now let \(A=\exp(C+1)\), \(z=k^A\) and \(Y=\exp((C+0.1)k)\).
The same formulas give \(\log\delta_d=-(C+1+o(1))k\) and
\(\sum_{D\le Y}|U_D|\le\exp((0.1+o(1))k)\).
If little-o fails, take arbitrarily long progressions of \(k+1\) primes
at height at most \(\exp(C_0k)\) for some fixed \(C_0\). Choose \(C>C_0\)
before fixing \(A\). Since \(Q\mid d\), we have \(d>z\) eventually.
Drop the first prime. The remaining start lies in \(J_d\), since
\(\exp(C_0k)<H/2\) eventually. Thus uniform vanishing for every fixed
\(C\) suffices. A rough composite family could defeat this approach
without deciding the original question.

Prove, uniformly for every allowed step, that eventually
\[
 \boxed{\displaystyle\sum_{D>Y} U_D\le \exp(0.5k).}
\]
One survivor contributes \(1/(H\delta_d)=\exp((1+o(1))k)\), so the
estimate would force \(R_d=0\). Conversely if \(R_d=0\), the high sum
equals the negative low sum. Thus on this **stronger rough problem** any
fixed exponent strictly between \(0.1\) and \(1\) is equivalent for eventual
exclusion. Changing the threshold earns no mathematical credit.

## A test for either cutoff

Group supports by their largest prime \(p\).
Before subtracting low products, the group is
\[
 \frac{v_p S_{<p}-H_p}{H(1-v_p)\prod_{q<p}(1-v_q)},
\]
where \(S_{<p}\) counts starts surviving all smaller primes and \(H_p\)
counts their hits at \(p\). This follows by expanding the smaller factors
first. Test a **signed** bound on the combined deficits over consecutive
prime ranges, with explicit control of the last surviving start. The formula
itself telescopes back to the count. Averaging over \(d\) or assuming
independence after sieving leaves the required estimate open.

The finite regression in tests/test_erdos_agenda.py expands every support
using rational arithmetic, including steps with extra prime divisors.
It checks normalization, complete periods and remainders. It gives no
asymptotic evidence. This is a host derivation using standard inputs.
Its novelty and independent proof review remain open.
