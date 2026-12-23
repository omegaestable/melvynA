# Non-blind audit of run bc3a37d010724a16 routes

This concerns `.melvyn/runs/bc3a37d010724a16/report/research-routes.md`
as read on 23 December 2026. It records intermediate model claims and
does not assess a later draft or establish Erdős 200.

## False truncation claim

The report defines `P_A=product_{k<p<=Ak}p` and
`D_A=product_{k<p<=Ak}(1-(k-1)/p)`. It correctly obtains
`log P_A=(A-1)k+o(k)`, but then infers `P_A<=sqrt(B)` from the **upper**
bound `log B<=(C-1)k+o(k)`. An upper bound cannot give the lower bound
needed for that comparison. The ensuing anchored claim
`N_A(B)<=2B D_A` is actually false.

For every fixed `C>1`, `1/2<theta<1`, `A>1` and all sufficiently large
`k`, put `L=(k-1)Q` and choose a prime `M` in `[1.1L,1.2L]`, which
exists by the prime number theorem. Here `log L=k+o(k)`, so
`M<=exp(Ck)` eventually, and `M^theta=o(L)`. The endpoint formula gives
`B=1`, but `P_A=exp((A-1+o(1))k)>sqrt(B)=1`. Because the report's
`N_A` includes zero and zero is always a survivor, `N_A(B)>=1`.
Meanwhile `2B D_A=2D_A` tends to zero, by the prime number theorem and
`1-x<=exp(-x)`. Thus the claimed bound fails for arbitrarily large `k`.

An exact finite check uses `k=17`, `Q=510510`, prime `M=8984981`,
`theta=3/4` and `A=3/2`. Here `B=1`, the band consists of primes 19
and 23, and `D_A=21/437`. The anchored survivors are exactly `{0}`,
so their count is `1>42/437=2BD_A`. The calculation is reproducible in
`tests/test_erdos200.py`; it is not itself an asymptotic proof.

Complete-period counting instead gives
`N_A(B)<=(B+1+P_A)D_A`. An upper bound of order `B D_A` requires a
separate lower bound on `B/P_A`. The report's assertion
`(k-1)/p<=1/A` for all `k<p<=Ak` is also false near `p=k`; the later
inequality `-log(1-u)>=u` requires only `0<u<1`, which holds.

The claim `B=M/((k-1)Q) exp(O(1))` requires the nonempty case `B>=1`;
it cannot hold when the floor defining `B` vanishes.

## Selberg denominator and large-sieve scope

The skeptic defines `g(d)=nu(d)/d` for squarefree `d|P(z)`, but writes

    G_D(D)=sum_{d<=D,(d,P(z))=1} g(d).

Under its own stated domain for `g`, the other summands are undefined;
if one also imposes `d|P(z)`, only `d=1` remains. The standard optimized
Selberg denominator instead sums over squarefree `d<=D` supported on
the sieve primes with local factors `g(p)/(1-g(p))`; this requires the
appropriate optimal weights and is not derived in the report. For
arbitrary weights the exact density main term is the quadratic form
`sum_{d,e}lambda_d lambda_e g([d,e])`. Thus the displayed optimized
formula is not justified as stated. Treating the written denominator
as the trivial value 1 can lead only to a weak bound, rather than an
automatic contradiction; whether an inequality holds for a particular
choice of weights needs its own calculation.

The route's final unconditional large-sieve claim needs the restrictions
`Q_0<=sqrt(B)` and `Q_0<=y` and a sufficiently large `Q_0` to produce a
`k log k` denominator. None follows from an upper bound for `B`. For
the anchored set, the example above has `B=1` and contains `m=0`, so a
uniform claimed bound of order `B/(k log k)` is false. A later postdoc
does explicitly restrict `Q_0<=sqrt(B)`; the scope error identified
here is in the route's final unqualified claim and should not be
attributed to that later qualification.

The report also asserts that residue-class approximation incurs an
actual error of at least one per nonzero divisor. That is unjustified:
complete periods may have zero error and signed errors can cancel. A
positive triangle **upper-error budget** may prevent a particular proof
from certifying zero, but is not a lower bound on actual errors.

## Unaffected observations

The forbidden residues are distinct and nonzero for `k<p<=M^theta`,
zero difference is an anchored survivor, and a small complete-period
density does not itself control an incomplete interval. These facts do
not rely on the false period-size comparison. Any later draft must be
examined separately for its own quantifiers and claims.

## Subsequent author manuscript

The author stage later completed; its manuscript is recorded in the
`research/author` call receipt. The author correctly makes
`P_A<=sqrt(B)` an explicit condition (9), and states that the upper
bound on `B` does not imply it. The earlier false unconditional
truncation claim therefore should not be attributed to the revised
fixed-`A` claim. The manuscript nonetheless has these separate issues:

1. Its equation (4) claims
   `log B=log(M/((k-1)Q))+o(1)`. In the prime-endpoint family
   `M in [1.1L,1.2L]`, `L=(k-1)Q`, we have `B=1`, while the right
   side is bounded below by `log(1.1)+o(1)`. The floor only permits an
   `O(1)` error uniformly, which suffices for the following `o(k)`
   estimate.
2. Its proposal `A=1+s`, `s approximately log B/(4k)`, need not
   enforce (9). Take `k=p-1` for arbitrarily large primes `p`, put
   `L=(k-1)Q`, and choose prime `M in (kL,2kL)` by Bertrand's
   postulate. Then `k-1<=B<=2k` for large `k`, while `M<=exp(Ck)`
   for every fixed `C>1`. For `s=log B/(4k)`, the interval `(k,Ak]`
   contains `p=k+1`, so `P_A>=k+1>sqrt(B)`. In addition, the displayed
   fixed-`A` prime-sum asymptotic cannot be substituted without proof
   when `A` tends to one.
3. Equation (17) retains the malformed Selberg denominator. Unlike the
   skeptic, the manuscript defines `g(d)` for all squarefree `d` with
   prime factors greater than `k`, so its displayed sum can contain
   primes greater than the cutoff `z`: it is not simply undefined.
   Nevertheless it is not the standard optimized denominator and the
   manuscript gives no derivation of the displayed upper bound. For
   arbitrary weights, the quadratic form described above is the
   justified main term. No claim is made here that the malformed
   inequality is false for every special endpoint.
4. In the definition of `N_A(B)` in (10), the quantifier `p<=Ak`
   omits `p>k`, so `(jQ)^(-1) mod p` is undefined for primes dividing
   `Q`; the surrounding discussion makes the intended restriction
   apparent. The subsequent sentence `p>Ak` reverses the prime range;
   the needed fact is simply `p>k`.

These points concern the author's partial manuscript, not a claim of a
solution. A later referee's gap verdict about the open target does not
by itself detect or repair the mathematical issues above.
