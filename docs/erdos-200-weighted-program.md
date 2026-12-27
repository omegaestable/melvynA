# Erdős 200 weighted-conductor program

The [target](https://www.erdosproblems.com/200) is whether the maximum length of a prime arithmetic progression in `[1,N]` is little-o of the natural logarithm of N. The [fixed prime endpoint slice](erdos-200-prime-endpoint.md) and [previous partial results](erdos-200-session-2026-12-23.md) supply context. **The weighted reduction is a candidate. Its correctness and novelty remain open.** No reviewed bound supplied here excludes all positive survivors.

For the later Sol and Kimi work see the [December 27 audit](erdos-200-expert-audit.md#the-useful-sol-idea-and-its-limit).
It corrects the scale of the Bonferroni remainder and isolates what the
twisted sum can prove. The [exact fixed-step grouping result](erdos-200-grouping.md)
uses a different product and cannot certify the polynomial coefficients here.

## Recovery and provenance

In campaign `e8269f2e476049e1`, research journal `58d59549596148f9` recorded a successful Professor response, constructive and skeptical follow-ups, and Sol's subsequent audit. The log's `handoff_error` records “Complete required derivation exceeds the input allowance”. The later author received only one completed referee report. This is not two independent reviews of the reduction.

The new campaign reads the pinned historical manifest and Professor receipt if the journal is locally available. It verifies the journal and imports the full mathematical response, all three assignments and seven subsequent dispatch outcomes into the new campaign's `theory.db`. The task IDs are `audit-weighted-transfer`, `positive-phase-B1` and `countertest-early-hit`. Sol's audit is the receipt at `research/sol/wave-1`, SHA-256 `8816d8dcdd541f26ea95cf9e2103525866906cd0710cd3ab75f48cc63f10d53b`. It endorses the construction, checks the deletion argument and proposes a stronger conditional early-hit test. It supplies no uniform signed estimate. It saw the proposal and cannot count as a blind review.

A clean checkout uses a [curated specification](../src/melvyna/erdos_program.py) and reports the missing private journal. Private transcripts are not committed. To inspect the complete local argument in a **new, initialized campaign**, use the project Python environment and substitute the campaign ID.

```python
from contextlib import closing
from pathlib import Path
from melvyna.theory import Theory

with closing(Theory(Path(".melvyn/campaigns/CAMPAIGN"), readonly=True)) as graph:
    entry = next(e for e in graph.interventions() if e["run"] == "58d59549596148f9")
    print(entry["brief"]["feedback"]["retained"])
    print(entry["brief"]["tasks"])
    print(next(r["text"] for r in entry["responses"] if r["slot"] == "research/sol/wave-1"))
```

## Mathematical tests

Fix `C>1`, `1/2<theta<1`, prime `M<=exp(Ck)`, `y=M^theta`, the primorial `Q` through k and `B=floor((M-floor(y)-1)/((k-1)Q))>=1`. For each positive `m<=B` let `I_p` mark whether p divides any term `M-jQm` with `1<=j<k`. Only primes `k<p<=y` occur in the product. Set `u_p=(k-1)/p`, `g_p=(u_p-I_p)/(1-u_p)`, `g_D=prod_{p|D}g_p`, and `A_D=sum_{m=1}^B g_D(m)`. Write `L=log k` and `s=log(100B)`. The product of the terms bounds the sum of log hit primes by `Ck^2`.

1. Independently verify the discrete approximation at zero. For `d=ceil(10s)`, the proposed W has value 1 at zero and magnitude at most `exp(-d)` at integers 1 through R. Check the degree and scaled coefficient norm separately. The [exact rational test](../tests/test_theory.py) checks the values at every integer in those intervals for `B=1,10` and `R=2d,2d+1,4d+1`. This finite check covers the switch to Chebyshev factors. It cannot justify the asymptotic estimates.
2. Check the support deletion for fixed but arbitrarily large block count J. Recompute conditional coefficient extraction and bound the polynomial tail above R, including the switch at `s=k/L`. Verify that all surviving squarefree conductors satisfy `Ck<log D<<k^(3/2)sqrt(s)` and `omega(D)<<k sqrt(s/L)`.
3. Check the pointwise absolute weighted mass bound `sum |c_D g_D|<=exp(O(k sqrt(s/L)))`. Examine repeated indices before substituting the normalized variables.
4. Verify uniformity and normalization. An error of `1/(100B)` per positive input in approximating its survival indicator by `F=sum c_D g_D` gives total error at most 0.01. The survivor count T is integral. Dividing T by the complete-period density need not preserve integrality.
5. Even granting the preceding estimates, prove `sum c_D A_D < 1/2` on the actual interval. The all-zero hit pattern respects the log budget. The common positive argument is essential.
6. At `B=1`, compare `F(0)-F(1)` against `3/4`. A surviving input gives zero difference. A rejected input would give a difference at least 0.98 under the proposed approximation. Test endpoints with no early hit under the actual congruences. Sol's proposed necessary early-hit condition applies to the stronger every-shell estimate and does not prove the weighted signed bound.
7. Audit transfer to the original target by retaining terminal terms of a hypothetical long progression, tracking the primorial and enlarging C if needed. A result for `B=1` alone leaves the other positive intervals open.

## Reading the graph

`graph.frontier()` ranks open questions and disputed steps. Scores are heuristic priorities using kind, downstream uses, review state, recorded objections and experiments, and argument length as a cost proxy. `graph.get(claim_id)` returns the full version, evidence locator, owner and dependencies. A graph card is a statement with its premises, not a proof. Model-provided dependency links may be incomplete. Similarity detection normalizes selected synonyms, mathematical typography and simple comparisons. It may miss paraphrases or flag distinct propositions. All arguments remain in the graph or their original journal.

For a checked correction in an inactive campaign, open the graph for writing, add a replacement with a source and call `graph.invalidate(old_id, reason, replacement=new_id)`. For a checked refutation omit the replacement. This marks all downstream claims stale immediately. A model's objection alone does not authorize a refutation. Newly initialized campaigns inherit completed graphs and replay those decisions. Active campaigns keep their frozen inputs. A blind review label records review evidence, never a Lean build or a solution of the open problem.
