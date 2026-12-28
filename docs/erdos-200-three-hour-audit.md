# Erdős 200 · three-hour campaign audit · 27 December 2026

**Unsolved.** For integers \(N\ge2\), let \(L(N)\) be the maximum length
of a progression \(a,a+d,\ldots,a+(k-1)d\) of primes at most \(N\), with
integers \(a\ge2,d\ge1\). Is \(L(N)=o(\log N)\)?
The strongest supported global bound here remains
[\(L(N)\le(1+o(1))\log N\)](erdos-200-target.md#elementary-bound).
Two [scoped estimates](#what-to-carry-forward) narrow the signed sum and
identify a cancellation that any proposed proof must preserve.

Campaign `489ab72fb1744a9f` is paused. Astra max returned an opening after
23 minutes 37 seconds. **No follow-up reached Astra.** The first exchange
stopped 305 bytes over a local limit on a prerequisite Sol call. The next
two councils failed different eligibility checks. The dollar cap still
had $88.856 unreserved. A fourth council has one pending Kimi dispatch.

## Reconstructing the run

The audit checked all seven child journals against the campaign's manifest
digests. Elapsed times below start at the first dispatch, 15:26:14 local
time in Costa Rica. The paused state file was last written at 18:29:06.
That file time is a local observation. The last recorded receipt was at
elapsed 2:55:21. Durations of overlapping requests must not be added to
estimate wall time.

| Elapsed | Child journal | Dispatched / usable | What happened |
| --- | --- | ---: | --- |
| 0:00:00–0:23:37 | `27ca2f5581db486e` | 1 / 1 | Astra max returned a partial argument. No complete manuscript went to review. |
| 0:23:37–1:07:52 | `41b26ec294bc4662` | 23 / 23 | Opening crux. A new signed discrepancy question emerged. Both scoped reviewers reported a gap. |
| 1:07:58–1:26:06 | `59e8353b9bb040dc` | 8 / 8 | Kimi initially confirmed the obstruction at 1:11:38. Sol failed preflight. Five subsequent writing and attack calls took 14:28. |
| 1:26:07–1:52:40 | `bb965737ebab49e8` | 21 / 21 | Exact-prime tail. The author declared a repeat and omitted the same-line reason for the open task. No eligible nomination. |
| 1:52:40–2:41:53 | `a6b4cf2db518427f` | 23 / 23 | Weighted endpoint. Both scope decisions left the task open. One lemma pass and one gap. The inherited visit cap blocked nomination. |
| 2:41:53–2:47:51 | `1b8ddb7283044f1d` | 3 / 3 | Sol xhigh made two independent attempts and synthesized a product cutoff and a test for cancellation. |
| 2:47:51–pause | `89c74e2f4cab4498` | 10 / 9 | Independent rigidity. The other Kimi seed returned. `panel07/postdoc_seed` has no receipt or final usage. |

| Requested model | Calls | Usable | Input tokens | Output tokens | Median finished call |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek V4.1 Flash | 41 | 41 | 1,659,752 | 835,311 | 193 s |
| Inkling 2 Small | 27 | 27 | 493,260 | 133,036 | 30 s |
| Kimi K3.1 Pro | 15 | 14 | 419,330 | 239,686 | 632 s |
| GLM 5.4 | 2 | 2 | 10,906 | 8,828 | 58 s |
| Sol | 3 | 3 | 74,034 | 32,118 | 112 s |
| Astra | 1 | 1 | 8,875 | 71,865 | 1,417 s |
| **Total** | **89** | **88** | **2,666,157** | **1,320,844** | |

Usable means a successful, nonblank response from the requested model.
There were zero returned blanks, wrong models or provider failures. The
pending dispatch is excluded from token and duration totals. Sol's local
rejection created no dispatch. Of 18 inherited open tasks, 17 were
deferred and one reached its visit limit. There were zero new double
passes on scoped lemmas and zero complete root candidates.

DeepSeek and Inkling took 68 of 89 requests, including work on blind reviews.
The three completed councils also put **two sequential rounds of Kimi**
on the critical path. Their slower seats took 655 + 786, 756 + 693 and
827 + 1,180 seconds respectively. Together the two rounds occupied about
82 of the councils' 120 minutes. The serial writing, attack and repair
sequences took about 42 minutes across the three councils and the exchange,
including the initial drafts. Dropping only the fastest workers would have
left much of the wait intact.

The historical $100 OpenAI ceiling reserved $8.192 for the opening and
$2.952 for supervision. At the configured ceilings, reported token usage
corresponds to $4.453900 and $0.777906 respectively, $5.231806 combined.
All four paid charges remain unconfirmed. Project charges are unknown.
The audit has neither reconciled nor retried any dispatch.

## Why the first handoff stopped

The two initial exchange calls used the author family for strategy and
criticism. A fresh Kimi response at **low** effort said the problem was
blocked, although the council had used high effort. This was a provisional
decision under the frozen policy. Two Sol developments and another Kimi
decision still had to succeed. The first Sol request measured 96,305 UTF-8
bytes for a 96,000-byte ceiling. The provider never received that request.
The later three Sol calls belonged to supervision and could not complete
the old exchange.

The [read-only replay](../examples/erdos200/replay_expert_led.py)
reconstructs 96,305 bytes from the saved undelivered packet. Omitting only
uncited search metadata gives 93,468. In the new pair layout the projected
minimum Astra request is **90,244 bytes** with the original proof, the
matched Kimi attempt and its test, and the historical decision as a size
sample. Repacking the old opening with the two estimates below and Sol's
full advisory gives 27,077 of 32,000 bytes, including the 128-byte guard.
The packer checks whole citations transitively. An ordinary use of
the verb “repair” had pulled an unrelated revision back into the packet.
A cited revision must still travel with its dependencies. If essential
evidence exceeds the limit, the runner records the undelivered packet and
stops that handoff.

The projection recovers the mathematical payload exactly after serialization.
It does not predict a fresh high-effort answer, establish eligibility or
guarantee that a later request will fit. Resuming this parent preserves the
old protocol. Use the [expert-led preset](runner.md#professor-first-erdős-200)
only for a separately authorized new campaign.

## Mathematical findings by route

**Astra opening.** With \(Q=\prod_{p\le k}p\), \(H=\lfloor e^{Ck}\rfloor\),
the opening proposed a count of \((k+1)\)-term progressions bounded by
\[
 \frac{H^2}{(k-1)Q}\exp(-\lambda k/\sqrt{\log k}),
 \qquad 0<\lambda<\sqrt{2(C-1)} .
\]
Even granting the estimate, its logarithm is \((2C-1+o(1))k\).
The average leaves exponentially many possible progressions. The proposed
uniform extension to a polynomial sieve cutoff needs a stronger estimate
on the actual intervals. The opening received no correctness votes.

**Opening crux.** For \(C=3\) the joint draft put the absolute accounting
at \(H\exp((360/151+o(1))k)\). Its proposed sufficient one-sided bound
has exponent \(2-\varepsilon\) after removing \(H\). Thus the required
gain in the exponent exceeds \(58/151\). A smaller-order correction to
the support count cannot pay it. The reviewers flagged an unproved
discrepancy estimate and its application to coefficients varying with the
step. The complete-period mean gives no control of this signed error on
the selected intervals. The claimed upper bound remains unverified.

**Exact-prime tail.** The reduction to excluding every surviving start
was already available. The next draft also lost a factor in the Euler
product. At \(t=3\log\log k/\log k\) the term
\(k k^{-t}/(t\log k)=k/(3(\log k)^3\log\log k)\) grows. The displayed
calculation cannot give \(o(1)\) from it. The weaker \(o(k)\) suffices
for the old cutoff. A bound for just one fixed \(C\) cannot by itself
prove the required conclusion for all \(C>1\).

**Weighted endpoint.** The step was \(Q\), the cutoff \(k^3\), and the
weight had shoulders outside the proposed interval. A surviving point
need only be rough and may lie on a shoulder. The scoped reviews split
on the grouped lower bound. The key distinction is between a zero **hit
bit** and a zero **centered factor**. When an old bit is 1, replacing it
by 0 makes the factor \(v_p/(1-v_p)\). That is consistent with the proposed
multiplier applied to the old factor \(-1\). A repaired argument still
needs to define the grouped coefficients, justify the polynomial on every
modified pattern, and control the discarded frequencies after weighting.
The two votes remain recorded. This was the second visit counting
`f664fa0e9bd14bc6`. The visit cap blocked the follow-up even though a
new tested question was available.

**Independent rigidity.** At \(p_i=a+id\), reducing modulo \(p_j=a+jd\)
gives \(a p_i j(j-i)\equiv(dj(j-i))^2\) by substitution alone.
The congruence also holds for composite moduli. A contradiction using a
nonresidue here would already require excluding the configuration. Any
replacement needs an independent use of primality.

## What to carry forward

1. **[Rare starts](erdos-200-sparse-hits.md).** Sol's pointwise bound on
   the product of hit primes leads to two absolute cutoffs. The host
   counts starts near the maximum by CRT factorial moments. This increases
   the allowed \(\log D\) by \(Ck\) and raises the support cutoff by
   \((a_*-\log(2a_*/C))k/\log k+O(1)\), \(a_*=\min(1,C/2)\).
   The normalized discarded mass is at most \(e^{-sk/2}\) for fixed slack
   \(s>0\). The remaining region must satisfy **both** strict inequalities.
2. **[Two signed sums](erdos-200-two-sums.md).** Sol used a CRT class and
   multipliers in \(\{-1,0,1\}\). The host chooses the class to avoid only
   the high-density hit primes and obtains a pure sign test. For every
   permitted step there is a partition of the retained supports with sums
   \(E\) and \(O\) satisfying
   \(\min(E,-O)\ge\exp((\log2-o(1))k\log k)\).
   The untwisted sum has magnitude at most \(H+1\). A large relative
   cancellation is already forced, yet the absolute error must be below
   one survivor.

**Outstanding test.** Prove \(E+O\le1/2\) uniformly for every admissible
step and each fixed \(C>1\) for all large \(k\), or construct unbounded
survivors at one fixed \(C\). As a diagnostic, Sol suggested starting at
\(C=3,d=Q\), screening through \(H^{1/3}\), and letting \(h\) count
distinct hit primes up to \(\sqrt H\) above that cutoff. Write \(b_j\)
for the number of screened starts with \(h=j\). Test a polynomial \(P\)
of degree \(m=\lfloor k/2\rfloor\) with \(P(0)=1\) against
\(\sum_j b_j P(j)^2\le1/2\) on the actual interval. The zero bin alone
counts prime starts. First check feasibility. If \(b_1,\dots,b_{m+1}>0\),
interpolation at zero and Cauchy–Schwarz give the lower bound
\[
 \sum_j b_j P(j)^2\ \ge\
 \left(\sum_{j=1}^{m+1}\binom{m+1}{j}^{\!2}/b_j\right)^{-1}.
\]
Indeed the interpolation coefficients at zero are
\((-1)^{j-1}\binom{m+1}{j}\). This can rule out that certificate without
producing a prime progression. Success on the single test step would
still leave the other steps and heights.

## Reproduction

With the original private journals available, run the following offline.

~~~powershell
.\.venv\Scripts\melvyna.exe health 489ab72fb1744a9f
.\.venv\Scripts\melvyna.exe campaign-index 489ab72fb1744a9f
.\.venv\Scripts\python.exe examples/erdos200/replay_expert_led.py
.\erdos-continuous.cmd
~~~

The index writes a private 89-row timeline, receipt index and six
mathematical handoffs under `.melvyn/audits/489ab72fb1744a9f/`.
It separately identifies the completed `panel08/postdoc_seed` calculation
from the interrupted council. Only the Inkling side of the same rigidity
route can reuse that unverified argument. The other seat stays pending.
The [validation record](validation.md) separates the offline checks,
independent mathematical readings and historical provider results.
