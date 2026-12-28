# Erdős 200 after the interrupted campaign · 27 December 2026

**Unsolved.** If \(L(N)\) is the greatest length of a progression of primes
with positive common difference and last term at most \(N\), is
\(L(N)=o(\log N)\)? The best global bound justified here remains
[\(L(N)\le(1+o(1))\log N\)](erdos-200-target.md). No complete candidate
emerged. The [new grouping argument](erdos-200-grouping.md) identifies exactly
when one proposed absolute-value estimate can work in the fixed-step sieve.
The missing step remains a **signed** estimate uniform in the step, even
when just one start survives.

## What actually returned

Campaign `13037b0aee714705` is paused. The 89 calls in the mid-run observation
and the saved parent summary both predate the stop. Verification of all nine
child journals gives six finished councils, a seventh interrupted during
postdoc work, one opening and one exchange. The concurrent third council is
stored before the exchange it overlapped.

| Model | Dispatches | Usable replies | Unknown outcomes |
| --- | ---: | ---: | ---: |
| DeepSeek V4.1 Flash | 58 | 57 | 1 |
| Inkling 2 Small | 57 | 57 | 0 |
| Kimi K3.1 Pro | 30 | 28 | 2 |
| GLM 5.4 | 2 | 2 | 0 |
| GPT-6.2 Sol | 2 | 2 | 0 |
| GPT-6.3 Astra | 1 | 1 | 0 |
| **Total** | **150** | **147** | **3** |

Usable means a successful, nonblank reply from the requested model. The
unknowns were an HTTP 520 on `panel05/2/attack` and two interrupted Kimi
streams in the last council. There were no additional blanks. All 18 inherited
assignments remained open. The opening was the only Astra dispatch. The two
Sol calls developed and challenged a single blocker.

The opening reserved $8.192 and Sol reserved $1.968. Of the $100 ceiling,
$89.84 was unreserved. The local token estimate was $5.096708. Actual billing
and project-worker costs remain unconfirmed. The audit made no provider calls,
changed no reservations and left the campaign and its judgments intact.

## Which arguments survived inspection

1. **Opening crux** · `1ad42f7c05c34b88`. DeepSeek rejected an invalid
   equality. If \(s_j=\sum_{D\in B_j}u_D\) for disjoint bins covering the
   terms, the triangle inequality gives
   \(\sum_j |s_j|\le\sum_D|u_D|\). The two terms \(1,-1\) in one bin
   already give strict inequality. A large mass before binning need not
   force any large bin. This refutes a proof step. The prime question
   survives. Four colonless headings hid the author's explicit refutation.
2. **Deletion audit** · `53942998044e4c01`. One referee passed the partial
   lemma and the other lacked the underlying probability law and coefficient
   definitions. Those must accompany the derivation. Even assuming
   \(|S_B-T|<2\cdot10^{-6}\) and \(T\) a nonnegative integer, one gets
   \(S_B<1/2\iff T=0\). The approximation gives no reason why \(T=0\).
3. **Concurrent slab test** · `aae9b9ff7a204e99`. Hit calculations exposed
   a pointwise remainder problem. Neither a uniform covering nor a verified
   unbounded uncovered family emerged. The two reports were gap and uncertain.
   The old director considered only the last stage for escalation.
4. **Arithmetic rigidity** · `130a8872650a4863`. The proposed nonresidue
   test is circular. Write \(p_i=a+id\). Modulo \(p_j\), substitution of
   \(a\equiv-jd\) gives \(a p_i j(j-i)\equiv(dj(j-i))^2\). A contradiction
   needs an independent reason for a nonsquare. More generally, if
   \((a,d)=1\) and all primes below \(k\) divide \(d\), the terms are
   pairwise coprime. A common prime divisor would divide \((i-j)d\), hence
   \(d\), then \(a\). Quadratic reciprocity for Jacobi symbols applies to
   these odd terms even if they are composite. A new argument must say
   where it uses primality or restricts the composite tuples too. The wrapped
   manuscript also put its task declaration on the derivation heading.
5. **Exact tail and high conductors** · `7fcf32cfa0294aeb` and
   `f664fa0e9bd14bc6`. The first returned to an existing equivalence. The
   second lacked an unambiguous change declaration. Revision checks retained
   the prior versions. A different exponent between the known low-product
   bound and the cost of a survivor leaves the same exclusion problem.

In a read-only reclassification of the six manuscripts, the old two
reductions and four unclassified drafts became four reductions, one
refutation and one unclassified draft. Five had a recognizable Kimi attempt
and a distinct response on the same side. Four also had a classified change.
These are potential inputs to a fresh diagnosis. None gained a review vote
or a paid entitlement.

## The useful Sol idea and its limit

In `5470f64661ab407f`, Sol proposed mixing many primes before taking
absolute values. Kimi recast the test as a twist supported on the hits of
one integer missed by the mixed primes. The proposed obstruction for the
weighted \(B=1,\ z=k^3\) packet has scale at least
\(\exp((\log 3-1-o(1))k)\), above the desired \(\exp(0.08k)\).
The former concerns grouped absolute mass. The latter concerns the original
signed sum. A lower bound after changing signs cannot refute that upper bound.

**One correction to the reconstruction.** In Sol's CRT witness let
\(0<\eta<1\) be fixed, \(l\) the largest odd integer at most
\(\eta k/(8\log k)\), and \(\mu=\sum_{p\in V}k/p\le\eta k/(100\log k)\).
For large \(k\), \(\mu\le(l+1)/10\). The ratio test and
\(j!\ge(j/e)^j\) give
\[
 \sum_{j>l}\frac{\mu^j}{j!}
 \le \frac{(e/10)^{l+1}}{1-1/10}=o(e^{-2\mu}).
\]
This gives decay on the scale \(k/\log k\). Kimi's stronger
\(e^{-\Omega(k)}\) claim does not follow and is false when \(\mu\)
is a fixed positive fraction of \(l\), by the first omitted term.
The weaker estimate suffices. Sol's aggregate CRT error is at most
\(2^{\pi(k)}(l+1)k^{4l}=\exp((\eta/2+o(1))k)\), negligible compared
with the main term \(\ge\exp(\eta k-o(k))e^{-2\mu}\).
For \(V=[e^{-\eta/100}k^3,k^3]\cap\mathbb P\), partial summation gives
\(\mu\sim\eta k/(300\log k)\) while \(\sum_{p\in V}\log p=\Theta(k^3)\).
This checks the size of a missed-set witness. The weighted polynomial
approximation, coefficient bounds and frequency truncation still need
their own independent audit before the full restricted claim can be used.

**A consequence for the exact problem.** The host adapted Sol's grouping
and Kimi's twist to the [exact product on starts](erdos-200-signed.md).
Set \(W=k\log k,\ z=\sqrt H\). Sum with signs over all choices in a set
of primes \(A\), then take absolute values by the support outside \(A\).
The high-product mass is at most \(e^{3W/4}\) **if and only if** \(A\)
already hits every start. Even adding the entire top band
\((e^{-C/4}z,z]\) to the sieve primes dividing the step misses many starts.
The [standalone proof](erdos-200-grouping.md) avoids the weighted filter
entirely. Two independent offline readers found no gap in this version.
The claim concerns the method and gives no improved global bound.

## Which consultations were lost

Five exchanges in the three parent records qualified after Kimi. Two
dispatched Astra. Three stopped locally at the byte check, including the
latest one after both Sol replies and the second Kimi diagnosis. A later
revision failure obscured the first failure in its parent summary.

| Parent | Undelivered exchange | Original bytes | Rebuilt bytes | Limit |
| --- | --- | ---: | ---: | ---: |
| `13037b0aee714705` | `5470f64661ab407f` | 97,915 | 92,779 | 96,000 |
| `6e01d677534e418c` | `6c16e9a9300642f6` | 99,226 | 93,500 | 96,000 |
| `70f01f10a53740e4` | `de8420f2b8504f59` | 98,078 | 94,471 | 96,000 |

Reproduce with `python examples/erdos200/replay_escalations.py` where the
private journals exist. The replay verifies sources, rebuilds the request,
decodes the sections and checks the selected proof and required findings.
The paid catalog supplied no larger verified windows. The 96,000-byte
ceiling stays in force. The replay establishes local fit only. A separate
historical overflow, `f64dca1b1660499d`, lacked complete parent accounting
and is outside this comparison.

## Next research decisions

| Principal question | Test that would change the next decision |
| --- | --- |
| Fixed-step signed exclusion | Control the signed sum of the deficits from two successive prime ranges on the actual interval, uniformly in \(d\). Identify which inequality survives when exactly one start survives the earlier range. |
| Independent arithmetic rigidity | Exhibit a simultaneous restriction that does not follow by substituting \(a=-jd\bmod p_j\) or by local residue avoidance. Quantify its effect on the last possible tuple. |
| Signed high-conductor cancellation | Compare the proposed inequality at the true coefficients and at the missed-start twist. If the same proof works for both, the absolute-value obstruction defeats it. Keep the weighted and exact coefficients separate. |

Rough constructions test a stronger sieve. Slabs address the restricted
endpoint case. Reopen a filter audit only when the current argument uses it.
The [runner](protocols.md#focused-mathematical-agenda) records these priorities
separately from the inherited assignment count. For a future authorized
campaign, measure how many distinct blocked implications reach Astra,
which tests survive review and what changed in the proof.
