# A diagonal obstruction to high-order uniformity

**Status.** Elementary diagnostic by the structural agent, 23 December
2026. An initial candidate received two local blind reports with conflicting verdicts; the corrected version below has not had fresh blind review or formal verification. See the audit at the end.
It concerns a possible additive-combinatorial method and does not solve
Erdős 200.

Let `G` be a finite abelian group of order `N`. For a complex function
`f:G->C`, write `||f||_{U^s}` for the usual normalized Gowers norm,
where `s>=2`. Then

    ||f||_{U^s} >= N^(-(s-1)/2^s) ||f||_{2^(s-1)}
                >= ||f||_infinity N^(-(s+1)/2^s).           (1)

The first inequality follows from the nonnegative iterated-derivative
formula

    ||f||_{U^s}^{2^s}
       = E_{h_1,...,h_(s-1)}
          |E_x Delta_(h_1)...Delta_(h_(s-1)) f(x)|^2,

where `Delta_h f(x)=f(x) conjugate(f(x+h))`. Keep the single choice
`h_1=...=h_(s-1)=0`; its inner average is
`E_x |f(x)|^(2^(s-1))`. The second inequality in (1) follows by keeping
a point where `|f|` attains its maximum.

In fact, for the singleton indicator `f=1_{0}`,

    ||1_{0}||_{U^s}=N^(-(s+1)/2^s).                        (2)

In the defining cube average, all `2^s` vertices lie at zero exactly
when the initial point and all `s` increments are zero. Yet the
singleton contains no nondegenerate arithmetic progression of length
at least two.

## The exponential-height, growing-order regime

Suppose `N` tends to infinity, `log N=O(k)`, and set `s=k-1`. Then

    N^(-(s+1)/2^s)=exp(-O(k^2/2^k))=1-o(1).

Consequently every function with `||f||_infinity=1` satisfies
`||f||_{U^(k-1)}>=1-o(1)`. This includes an indicator of a singleton,
whose nondegenerate progression count is zero. It also applies to the
mean-zero function `1_{0}-1/N`, for which the lower bound is
`(1-1/N)(1-o(1))`.

For a prime indicator on a cyclic group of size `Theta(exp(Ck))`, its
mean-zero balanced function has supremum norm `1-o(1)`, so its ordinary
`U^(k-1)` norm is likewise at least `1-o(1)`. The same elementary
obstruction applies after any normalization that leaves a bounded
function with supremum norm near one on a group of exponential size.

## Scope

The usual generalized-von-Neumann approach to a `k`-term progression
often seeks a small `U^(k-1)` norm. Equations (1)--(2) show that ordinary
high-order norm smallness is impossible at this group-size/order scale,
even for an AP-free singleton. They do not assert that the primes have
many nondegenerate progressions, and do not rule out direct correlations,
different norms, a treatment excluding degenerate cubes, or other
additive-combinatorial arguments. The obstruction is caused by
high-order diagonal cubes, not by an estimate on prime distributions.


## Audit of the initial candidate

Two local agents independently received the same anonymous candidate
(SHA-256 `49f843c8ce04ce807a05da11e4592825d7c12c6fe62f510e104e031692f3d22a`)
and returned conflicting reports: one passed, while the other found the
missing hypothesis that N tends to infinity for the centered singleton.
Indeed, on a group of order 2, that centered function is half a
character and its Gowers norm is always 1/2. The passing report
incorrectly inferred convergence to 1 under the weaker hypothesis.
The displayed lower bound and the uncentered singleton equality hold
without the added hypothesis. The correction above has not received two
fresh blind reports. These local reviewers are not evidence of
independent provider families.
