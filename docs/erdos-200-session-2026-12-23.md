# Erdős 200: research record, 23 December 2026

**Exact question.** If \(L(N)\) is the largest length of a nonconstant
arithmetic progression of primes in \([1,N]\), is \(L(N)=o(\log N)\)?

**Status: open in this session.** No proof or counterexample is claimed.
The requested minimum of two hours of work elapsed; the solve goal remains
unresolved.
The classical primorial argument gives \(L(N)\le(1+o(1))\log N\); Green
and Tao prove that \(L(N)\to\infty\). The [literature note](erdos-200-literature-2026.md)
records precise sources and the limitations of several known estimates.

**Main obstacle.** For a long candidate progression, the small-prime
divisibility conditions make its difference a multiple of a primorial.
The corresponding complete-period sieve density is extraordinarily small,
but the possible starts and differences occupy an incomplete triangle
inside a much longer CRT period. No estimate obtained here controls the
remaining signed, many-position contribution on that triangle. A small
periodic mean alone does not exclude an actual point.

## Strongest checked partial results

* [Bounded colors](erdos-200-bounded-colors.md): a labeled expansion of a
  joint square weight has negligible total contribution from terms using
  any fixed number of progression positions, with arbitrarily many origin
  factors, under an explicit parameter inequality. Two independent blind
  reports passed the frozen fixed-parameter claim in `709eba6485c444c7`.
  The uncontrolled complement can use more positions; this is not a
  proof of the prime question.
* [Primitive rough composites](erdos-200-rough-construction.md): for fixed
  \(J\ge2\), pairwise-coprime composite progressions of length \(k\),
  with all prime factors greater than \(k^J\), exist at height
  \(\exp(O_J(k\log k))\). Two blind reports passed the frozen construction
  in `e3ff9c12ea814098`. This height is larger than the \(e^{Ck}\) regime
  needed to contradict the target. No novelty or formal-verification claim
  is made.
* [Local obstruction and one-term reduction](erdos-200-local-obstruction.md):
  a sparse prime-like countermodel and a reduction to a stronger rough-sieve
  exclusion passed two blind reports in `643f8c00d1b043fd`. The note also
  gives a separate elementary primitive rough-progression construction at
  certain linear cutoffs, which does not address polynomial cutoffs.
* [Sieve-weight median](erdos-200-sieve-median.md): a quantitative median
  estimate for a divisor weight passed two blind reports in
  `55778fd1f3ec4a08`. It does not yield a prime-progression bound.
* [Periodic-majorant barrier](erdos-200-endpoint-dual-barrier.md): for the
  fixed-endpoint sieve, every global majorant assembled from periods at
  most \(e^{Ak}\) has full-period mean at least \(e^{-o(k)}\), even with
  signed summands. The frozen partial argument passed two blind reports in
  `a73328e6c7ea41dd`. It is a limitation on period means, not an
  impossibility theorem for the actual short interval.
* [Low-conductor Fourier lemma](erdos-200-low-conductor.md): under the
  explicit density and interval hypotheses, all nonzero exact-support
  groups with conductor at most the interval length contribute \(o(1)\)
  in aggregate. Frozen audit `9d9d50b3e5a84191` gave two blind passes.
  Larger conductors, including the dense complement, remain open.
* [Near-reciprocal-density conductors](erdos-200-endpoint-conductor-rankin.md):
  using the stated classical Kloosterman bound, all grouped nonzero
  conductors \(q\le\Delta^{-1}e^{-Dk}\) have an exponentially small
  aggregate contribution for a sufficiently large absolute \(D\). The
  frozen claim received two low-effort blind passes in `4e146cb5bc9f4f39`
  after two incomplete or disputed high-effort audits. One passing report
  misstated an optional numerical check, although its proof chain used the
  correct exponent; the linked note records this. Much larger conductors
  remain uncontrolled.
* [Positive-difference witness](erdos-200-endpoint-positive-witness.md):
  at an actual positive difference, a single exact-support projection can
  be exponentially larger relative to its value at zero difference. This
  rules out a proposed uniform pointwise comparison, not cancellation in
  the interval sum. Audit `83c007e470b242e4` gave two blind passes.

## Active approaches and precise limitations

The [growing-color extension](erdos-200-growing-colors.md) aims to control
roughly \((\log k)/C\) positions at a growing cutoff. Its two audit reports
accepted the displayed partial calculations in their detailed discussion,
but the workflow disposition `016f2eb5ea36409d` is **disputed**; it is not
recorded as two passes. The many-color complement is uncontrolled.

The [local nonnegative product](erdos-200-local-positive-product.md) is a
pointwise majorant whose sum differs from the exact rough-survivor count by
an exponentially small amount. Its complete-period mean is also small,
but its high-prime Fourier support is unrestricted. Consequently neither
fact bounds the actual triangle sum. The product has non-blind checks and
finite exact tests; its frozen local-product claims passed two blind
reports in `008c1e64fb1349bf`. A blind audit of a related
[bounded-color transfer](erdos-200-soft-product-colors.md), `2e01decf6e1249c1`,
is **disputed**: both reports accepted the displayed calculations in their
discussion but returned uncertain verdicts.

The [missing-color identity](erdos-200-missing-colors.md) rewrites the
remaining terms without discarding their divisor cancellations. It controls
some terms on a subregion with many infected positions and, conditional on
the disputed growing-color estimate, a second endpoint range. A middle
range and the nearly-rough points remain. The [many-color barrier](erdos-200-many-colors-barrier.md)
shows why taking absolute values after splitting all divisor choices loses
the necessary cancellation; that calculation has only non-blind checks.

The [survivor-color calculation](erdos-200-survivor-colors.md) shows
conditionally that a hypothetical survivor's labeled indicator signal can
concentrate on almost all positions. This is a pointwise diagnostic, not a
bound over the actual triangle. The [zero-mode note](erdos-200-zero-mode.md)
and [joint-majorant note](erdos-200-joint-majorant.md) preserve earlier
derivations and disputed reviews, including corrections to model reports.

The [general-roots countermodel](erdos-200-general-roots-model.md) is
conditional on a cited formal lemma; no local Lean build or axiom audit was
available. Model reports do not certify that source lemma.

## Next concrete test

The [factorial-moment route](erdos-200-factorial-moment-route.md) gives
an explicit sufficient estimate for the full endpoint exclusion, but its
central lemma is unproved and would force every candidate slice to contain
fewer than \(O(k/\log k)\) primes. A growing-order prime-tuple heuristic
suggests that the lemma may be false for some permitted parameters; this is
not a counterexample. The related [occupancy note](erdos-200-endpoint-moment-stress-test.md)
uses PNT, Mertens and pigeonholing to propose prime endpoints with
\(B=1\) and \(\Omega(\log k)\) prime positions. Its blind audit
`8c4d19b78f7044f2` is disputed: one pass, one uncertain, and no error
identified in the reports. It also gives an unproved class-moment
target for the \(B=1\) subcase; neither statement resolves the full
problem.

The [offset-average identity](erdos-200-factorial-moment-local-identity.md)
shows why a complete-period calculation alone does not provide the needed
moment saving: every selected set of \(r\) positions has the same exact
local density. It has not received blind review and does not rule out
cancellation on the actual positive-difference interval.
An attempted regrouping by the primes that are bad at a given point can
evaluate that point-dependent subfamily, but does not control its
complement; summing all supports returns the original sieve indicator.
It therefore provides no new upper bound for the signed large-conductor
aggregate or for the survivor count.

For the smallest nonempty interval, a new [endpoint-density candidate](erdos-200-b1-endpoint-density.md)
counts prime endpoints with \(B=1\). It proposes that the proportion
whose unique difference yields only primes is at most
\(\exp(-(I(A)+o(1))k/\log k)\), where
\(I(A)=A\log A-(A-1)\log(A-1)\) and \(1<A<2\) is fixed. This
uses complete periods in the *endpoint* variable and received two
independent low-effort blind passes in `f87c958efd954fef`; the note
records a minor misstatement in one report. Taking fixed \(A\) toward 2
after the limit gives a coefficient arbitrarily close to \(2\log2\).
The absolute
upper bound remains exponentially large and does not exclude a single
endpoint. A complementary [restricted-position construction](erdos-200-b1-prime-endpoint-countermodel.md)
indicates why testing only \(O(\log k)\) positions at a linear cutoff
cannot suffice; that candidate has non-blind checks only.

An [extension to growing difference ranges](erdos-200-endpoint-growing-difference-density.md)
proposes a relative endpoint bound uniformly for
\(1\le B\le K\), \(\log K\le c k/\log k\), and fixed
\(c<2\log 2\). It averages the local factors from primes dividing
the difference, rather than bounding each one separately. The new proof
has a non-blind check; audit `bfb7ae5b742840d6` is disputed, with one
pass and one uncertain verdict. The reports found no actual gap but one
misstated the zero residue, as documented in the note.
This range is still subexponential in \(k\); the bound does not exclude
individual endpoints and leaves the general case open.

The [finite \(B=1\) scan](../examples/erdos200/b1_scan.py) checks all
prime endpoints at \(\theta=3/4\) for \(3\le k\le16\); it finds
survivors for \(k=3,5,6,7,8,9\) and none for \(k=4,10,\ldots,16\).
For \(\theta=3/5\), the ten primes from 199 to 2089 with difference 210
are an exact \(B=1\) witness. These finite calculations do not establish
an asymptotic exclusion.

An [endpoint-relative sieve](erdos-200-endpoint-relative-sieve.md)
proposes a uniform bound for the actual survivor count:
\(T\le3B^{1-1/(40\log k)}\), with the definitions and quantifiers in
the note. It is a Bonferroni--CRT argument using a growing number of
positions, rather than a period-mean assertion. Earlier versions received
non-blind checks; the final constants were blind-reviewed in
`65651f6fccfe4f12`. The resulting audit is disputed: one pass and one
uncertain verdict. The latter report made an incorrect ancillary claim
about the role of prime \(M\), documented in the note. In the critical
regime \(B=e^{\Theta(k)}\), the
bound allows exponentially many survivors. It is partial and does not
settle Erdős 200. The [Bonferroni budget analysis](erdos-200-bonferroni-budget-barrier.md)
shows why this proof's absolute CRT-error budget cannot be pushed to an
absolute exclusion in the same prime band; it does not rule out signed
cancellation, a different prime range, or other sieve weights. This
diagnostic has not had blind review.

A separate [period-budget calculation](erdos-200-period-budget-and-linear-hits.md)
finds the optimal complete-period density obtainable from any set of
primes above \(k\) whose product is at most \(e^{Ck}\): its logarithm
is of order \(-k/\log k\), with an explicit sharp constant. It also
shows that each prime in a fixed linear band can divide at most one term
of an actual progression. Audit `c1a345e15cb74c6b` is disputed, with one
pass and one uncertain verdict. These are limitations on specified sieve
methods, not impossibility results for the prime problem.

The [linear-cutoff endpoint obstruction](erdos-200-endpoint-linear-cutoff-obstruction.md)
proposes an actual positive-difference construction with a prime endpoint
and prescribed composite terms, as well as a density-one statement for
exponential difference ranges. It has a non-blind check only and does not
address polynomial or prime-detecting cutoffs.

A proposed [near-linear cutoff transfer](erdos-200-endpoint-nearlinear.md)
would strengthen the relative saving to the scale
\(\exp(-\Theta(k\log\log k/\log k))\) when \(B\ge e^{\eta k}\).
It adapts the prior disputed differencing and polynomial-bracket argument
to a fixed prime endpoint and has a non-blind check. Its high-effort audit
`3af7b78d90554d0e` completed without usable reports: GLM returned HTTP 502
and DeepSeek exhausted its output allowance without visible text. The
separate low-effort audit `24a91ee0468740e6` is disputed: DeepSeek had no
visible answer and Inkling returned a gap verdict on the derivation of
the moment transfer and coefficient bounds. The asymptotic and its
consequences remain unverified. Even if correct, the bound permits exponentially many
survivors at the prime cutoff.

A [revised version](erdos-200-endpoint-nearlinear-revised.md) spells out
the differencing recurrence, collision averaging, coefficient norm and
external Weil input. It was checked non-blind, but audit
`86e9b41c894642e4` remains disputed: Inkling returned a gap verdict and
DeepSeek's answer was truncated even after raising the output ceiling to
24,576 tokens. The same approved model families and low reasoning effort
were used. The earlier gap verdict continues to apply to the earlier
version.

The [linear-cutoff construction](erdos-200-linear-cutoff-prime-endpoint.md)
gives exponentially many actual differences with a prime endpoint whose
terms all avoid primes up to a fixed multiple of \(k\), for suitable
endpoints \(M\le e^{Ck}\). It has non-blind checks only and says nothing
about primality or about polynomial cutoffs. The
[fixed-prime literature check](erdos-200-fixed-prime-literature.md) records
why an existing fixed-length count cannot be used uniformly at
\(k\asymp\log M\).

A [growing-tuple source check](erdos-200-growing-tuple-source.md) records
a directly relevant arXiv upper-bound statement and a finite counterexample
to its literal unrestricted formulation. Its application to the special
primorial offsets is conditional on a separately audited repair; even that
proposed bound would not exclude one progression. The journal version was
not checked.

Further work grouped the endpoint sieve by support in two prime-size
bands. The [band argument](erdos-200-endpoint-exponential-band.md) proposes
negligible sparse-low and sufficiently dense-high support groups; its
complement remains uncontrolled. The candidate has a noted wording error
in a parameter ordering. Its blind audit `5997f13b283f472d` is disputed:
one pass and one uncertain, with a separate error in the reviewers' example
of an uncontrolled support recorded in the note. The separate
[rank-one identity](erdos-200-redundant-high-rank-one.md), checked
non-blind and reconstructed without a found error by both reports but not
given two passing audit verdicts, shows that after all primes up
to \(\sqrt M\) are sieved, every high-support group is a nonnegative
Bernoulli weight times the unknown survivor count. Thus bounding its
central shell strongly enough to exclude a survivor would itself be
equivalent to solving the endpoint problem; it is not an independent
cancellation estimate. Finite examples exercise this identity but cannot
establish the asymptotic conclusions.

The [Lau comparison](erdos-200-lau-growing-dimension.md) records a 2026
preprint's growing-length almost-prime result and why its construction
does not supply the missing prime-endpoint estimate.

The [semiprime parity model](erdos-200-semiprime-parity-countermodel.md)
preserves ordering, pairwise coprimality and the prime-or-semiprime
classification, while constructing two families indistinguishable by
statistics of fewer than a positive fraction of their positions and with
different all-prime counts. This proposed countermodel omits the common
difference equations and therefore is not a counterexample to Erdős 200.
Its independent blind audit `c008d2a1c32b4369` returned two uncertain
verdicts, even though both reports reconstructed the argument without
finding a material mathematical gap. The proposed model remains disputed.

The [actual-interval correlation note](erdos-200-affine-high-prime-correlation.md)
gives an elementary obstruction to transferring full-period expectations:
two distinct primes greater than \(\sqrt M\) cannot both divide one term
\(M-jQm\), so the joint count is zero on the actual interval although its
complete-period mean is positive. Summed over such prime pairs the
discrepancy is of order \(B\). This exact identity has non-blind checks
only; it does not bound the prime survivor count. The note also makes
explicit the still-uncontrolled common-\(m\) semiprime reformulation.
It proposes, with a separate non-blind check, an exponentially small
relative bound for square terms when \(M\ge e^{(1+\eta)k}\); this
does not exclude even one possible prime survivor and has not received
two blind reviews.

The [fixed-prime-endpoint reduction](erdos-200-prime-endpoint.md) expresses
the possible differences as one integer variable avoiding explicit inverse
residue classes. It also shows that zero difference survives the periodic
sieve, so a translation-uniform discrepancy estimate cannot establish the
needed result. Audit `7d7c4af9d5c24ed5` is disputed: one reviewer passed the
partial reduction and the other rated the explicitly open discrepancy as a
gap. A [prime-band budget](erdos-200-endpoint-band-budget.md) proposes a
Parseval bound for all small conductors and additional groups in three
prime-size bands. Its blind audit `b880711e1480420b` is disputed: one
reviewer passed the partial estimate, and the other accepted the
calculations but rated the uncontrolled complement a gap. A subsequent
[Rankin and inverse-sum estimate](erdos-200-endpoint-conductor-rankin.md)
controls up to a fixed exponential factor below \(\Delta^{-1}\) under the
stated classical input and has two blind passes. Its complement contains
dense supports: almost all of the signal at zero difference is concentrated
near support size \(k\log k\) and conductor \(e^{\Theta(k^2)}\). The next test
is a pointwise, endpoint-uniform signed estimate for that complement on the
actual interval of positive differences; the concentration at zero alone
does not imply concentration there.
Complete-period densities, rough composites, and averages over endpoints do
not supply it.

Concretely, for fixed \(C>1\), \(1/2<\theta<1\), prime
\(M\le e^{Ck}\), let \(Q=\prod_{p\le k}p\), \(y=M^\theta\), and
\(B=\lfloor(M-\lfloor y\rfloor-1)/((k-1)Q)\rfloor\). For each
\(k<p\le y\), remove the residues \(M(jQ)^{-1}\bmod p\),
\(1\le j<k\), and let \(\Delta=\prod_{k<p\le y}(1-(k-1)/p)\).
The number of survivors in \([1,B]\) is \(B\Delta+\sum_{q>1}E(q)\),
where \(E(q)\) groups all frequencies of exact conductor \(q\). For a
sufficiently large absolute \(D\), the reviewed estimate controls the
groups with \(q\le\Delta^{-1}e^{-Dk}\). A concrete sufficient next test
is a **uniform signed upper bound**
\[
\Re\sum_{q>\Delta^{-1}e^{-Dk}}E(q)\le\tfrac12
\]
for all sufficiently large \(k\) and all admitted prime endpoints, with
the complete finite CRT expansion understood. Since \(B\Delta=o(1)\)
and the count is an integer, such a bound would exclude every survivor.
Proving it for every fixed \(C>1\), with the endpoint reduction's
quantifiers, would settle the original question. It has not been proved;
bounding the sum of absolute values is not known
to work, and a bound on a translated interval cannot suffice uniformly.

Finite rational identities and small examples are checked in
[`tests/test_erdos200.py`](../tests/test_erdos200.py). These checks do not
establish asymptotic claims. The full local suite passed 147 tests, and
Ruff checks and formatting passed for the changed tests and examples.
The independently rerun
[fixed-endpoint experiment](../examples/erdos200/endpoint_experiment.py)
enumerates the case \(M=999983\): the numbers of survivors for lengths
4 through 7 are 439, 34, 3 and 0. It cross-checks the counts against a
prime table. These finite results do not bound larger cases. Live council
`cdb60e45b2d54976` dispatched
all 230 planned calls: 200 student assignments, 10 postdocs, and 20 blind
reviews. Eighteen reviews completed; two GLM requests returned upstream
503 errors. All ten panel outcomes were partial, with no promotion and no
new live Professor call. The run reports its actual monetary cost as
unknown. A separate high-effort endpoint research run
`40295f86326e4ede` completed afterward as **partial**. Its Kimi postdoc
reported **blocked** on the signed multi-prime, large-conductor sum; one
review identified a gap and the other had no visible answer. Its strategy
contained a normalization inconsistency documented in [the focused-run
audit](erdos-200-focused-run-audit.md). Platform usage is team-wide and
cannot be attributed to either run.
The later two-referee audits `5997f13b283f472d` and
`c008d2a1c32b4369` both completed their two calls and are disputed, as
described above. Their actual monetary costs are unknown.
The subsequent audit `65651f6fccfe4f12` also completed its two calls and
is disputed; its actual monetary cost is unknown. Live discovery retained
the approved roster and model capabilities. The official API reference
was inaccessible to the web reader during this continuation; the local
same-day reference snapshot and successful direct discovery were used.
The subsequent worker-only research run `bc3a37d010724a16` ended partial;
its postdoc assessment was blocked, one review reported a gap, and the
other returned HTTP 502. A [route audit](erdos-200-run-bc3a-routes-audit.md)
records a false anchored counting claim and an ill-defined Selberg
denominator in its initial model attempts. The manuscript corrected the
first error's quantifiers but retained a malformed denominator, which its
completed review did not identify. Actual monetary cost is unknown.
The operator observed a platform reading of \$2.954893036 spent across the
entire team in its five-hour window; this was not independently verified,
is not a per-run charge, and may include other activity.

No new Professor call was made in this session. An earlier exact-problem
run `f0e68017ade14754` retains a total \$15.11424 reservation for three
Professor waves: two had no visible answers and one ended in HTTP 524.
Its final usage is unknown, and it requires reconciliation before any
retry of that consultation. An earlier run `d754751320474e40` records
an initial transport failure and a separately authorized successful
Professor retry; that retry supplied the council's frozen assignments.
That run reports a separate \$6.72 reservation and unknown actual charges.
No local
`lean`, `lake`, or Docker executable was found, so no local Lean build was
performed.

A [uniform-sieve application](erdos-200-uniform-sieve-endpoint.md)
checks the Ford–Konyagin–Luca growing-dimensional theorem against the
actual endpoint interval. It applies to selected tuples of order
a k/log k in exponentially long slices for sufficiently small a, but
its factorial loss cancels the leading saving and it does not cover
B=1. This is a non-blind source and hypothesis check, not a new
exclusion or a solution.



The [high-order uniformity diagnostic](erdos-200-high-gowers-diagonal.md)
shows why the ordinary growing-order Gowers norm cannot be made small at
the target scale: diagonal cubes already force the norm of a singleton
toward 1. The initial candidate drew conflicting blind local reports; one
correctly identified a missing growth hypothesis. The corrected version
has not received fresh blind review. This diagnostic does not exclude a
prime progression or rule out modified norms or direct correlations.


A [nondegenerate-cube check](erdos-200-nondegenerate-cube-obstructions.md)
shows that simply deleting repeated cube vertices loses the positivity
and counting control used by the standard argument. A separate
[planted-progression construction](erdos-200-planted-low-order-uniformity.md)
tests a blockwise alternative: low-order uniformity alone does not
exclude a single progression. The block-extension criterion recorded
there requires an unproved absolute estimate for prime progressions.
The cube calculation had one non-blind check; the planted construction
has not had two blind reviews. Neither proves or refutes the original
problem. The [correlation source check](erdos-200-correlation-uniformity-sources.md)
records why the inspected fixed-complexity theorems do not supply that
estimate.


Continuation checks: exact rational arithmetic verified the N=17 cube
example in the nondegenerate-cube note; the existing Erdős 200 test file
passed 31 tests with `.venv/Scripts/python.exe -m pytest
tests/test_erdos200.py -q`. These finite checks do not prove the
asymptotic assertions. The system Python lacked pytest, and `uv run
--locked` could not access its default cache; the existing project
virtual environment completed the test. No new live provider request,
Professor call, Lean build, or external publication was made.


The [one-residue short-interval route](erdos-200-short-interval-residue-route.md)
uses all the terms at once and gives a uniform calculation of d/phi(d)
for the actual differences. Its remaining one-sided character-sum
discrepancy is unproved and stronger than exclusion of a full prime
progression. Standard Brun--Titchmarsh and generic GRH bounds do not
supply the required absolute estimate. One non-blind technical check
found no substantive flaw; no blind review or Lean build was performed.


The [smooth-modulus source comparison](erdos-200-smooth-modulus-bound-check.md)
checks recent bounds against the primorial endpoint. Removing a fixed
exceptional prime factor from the modulus handles one hypothesis, but
the strongest checked global estimates still require the modulus to be
a fixed smaller power of the endpoint; B=1 lies outside that range.
The published character-sum interval-length hypotheses likewise do
not reach a length proportional to k. This is a source comparison, not
a proof audit or a new exclusion.


The [near-k CRT candidate](erdos-200-near-k-crt-bound.md) gives the
pointwise partial bound T<=B^(0.525+o(1)) when log B/log k tends to
infinity and log B<=0.01 k^0.525, using the quantitative
Baker--Harman--Pintz prime count. It does not exclude a single
progression: the selected local tests always admit m equal to the
product of their moduli. The frozen packet received two blind passes
in `6c8246d7079d4d14`, subject to the report qualifications in the
note; an earlier dual-pass audit was disputed because one report made
two false intermediate statements. The related single-prime divisor
certificate in the note was checked non-blind only.

The new finite CRT check is in tests/test_erdos200.py. The full suite
passed 148 tests, and Ruff lint and formatting passed. These checks do
not prove the asymptotic bounds. Three two-referee live audits were
dispatched (six calls total); actual monetary cost is unknown. The
first used an 8192-token ceiling and one review had no visible answer;
the final audit used 24576 tokens per reviewer. No Professor call or
Lean build was made. Current catalog discovery retained the approved
roster; the official API reference was inaccessible to the web reader.


The [divisor-backbone certificate](erdos-200-divisor-backbone.md)
replaces every candidate multiplier in sufficiently short slices by
a divisor of a computable gcd. The resulting candidates share an
explicit prime-progression backbone; any composite on it excludes
the whole slice. The generalized exact candidate/backbone packet had
two independent blind passes in c5a3a966cfcc4ba2, qualified because
one report also stated a false claim about rejected residues. An exact
counterexample to that extra statement is preserved in the note and
test file. Backbone primality can still hold, and no universal
exclusion is proved.

The [Kloosterman--CRT countertest](erdos-200-kloosterman-crt-countertest.md)
shows that strong nonzero local Fourier cancellation for each of a
fixed set of nearby primes does not imply cancellation of their
global signed convolution at the actual positive endpoint difference.
It was checked non-blind and does not address the unselected primes.
One two-referee provider audit was dispatched in this continuation,
with unknown actual cost; no Professor call or Lean build was made.
The official Open Math OS API reference was unavailable to the web
reader; direct catalog discovery retained the approved roster.
