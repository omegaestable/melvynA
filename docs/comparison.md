# One problem, three research workflows

On 21 December 2026 we gave all three workflows the original First Proof Batch 3, Problem 5 statement. The question asks whether a zero sum of three elements in a hyperfield implies a particular six-term cubic relation. The three occurrences of the mixed term matter. We evaluated the standard commutative hyperfield definition, including unique additive inverses.

**The strongest result was the Professor's proposed countable counterexample.** It survived reconstruction and an adversarial reading by the same worker family. Two independent blind reviews remain outstanding. The council identified a key gap in attempted proofs. Ultramath reported a counterexample under weaker axioms, leaving the standard formulation unresolved at the recorded checkpoint.

## What each workflow contributed

| Workflow | Evidence | Limitation |
| --- | --- | --- |
| Rotating council | 100 requests across ten panels. Six panels retained partial work, including two completed partial drafts and four collections of working notes. | No independent review pair completed. |
| Native Ultramath | One session, Inkling coordinator, Kimi Pro requested for the swarm. The coordinator recorded four accepted reports about the weaker reading. | The latest observed update still described ongoing work. A completed chat turn does not imply that all subagents finished. |
| Professor-assisted research | Two initial approaches, Kimi's diagnosis, then GPT-6.3 Astra at maximum effort. The [reconstruction](../examples/singleton/forest-audit.md) gives the construction and the forest argument. | The first request failed on quota. The separately authorized retry succeeded. The blind reviewers returned HTTP 502 and 503. |

The council correctly challenged an invalid inference. Membership in an expanded hypersum need not survive shrinking the three mixed terms to prescribed values. The [mathematical handoff](../examples/singleton/handoff.md) checks this and other failed routes. The Professor changed approach, constructing a hyperfield by adjoining witnesses to force associativity while preserving an obstruction on six boundary labels. [Executable checks](../tests/test_forest_obstruction.py) cover the polynomial identity and the possible small tree shapes. They do not certify the infinite construction.

## Where the council improved

| Phase | Calls | Complete answers | Blank | Truncated with text | Service errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial four panels | 40 | 5 | 29 | 2 | 4 |
| Collaborative continuation | 60 | 47 | 5 | 0 | 8 |
| Total | 100 | 52 | 34 | 2 | 12 |

The complete-answer rate went from **12.5% to 78.3%**. The continuation used shorter assignments, a 24,576-token ceiling, staged handoffs and explicit checks of prior claims. All six matched analyst and strategist pairs returned complete answers. Follow-up tasks received different notes. They cannot be scored as identical prompts. The focus questions and service conditions also changed, so the improvement cannot be attributed to any one intervention.

| Model | First 40 | Next 60 |
| --- | ---: | ---: |
| Inkling 2 Small | 1/16 | 23/24 |
| GLM 5.3 | 1/16 | 18/24 |
| Kimi K3.1 Pro | 3/4 | 6/6 |
| Muse Spark Open | 0/4 | 0/6 |

Every Muse assignment returned a service error. Completion measures usable delivery. It says nothing by itself about correctness.

## Usage and interpretation

The council logged 130,304 input and 472,441 output tokens where usage was available. The initial and continuation dispatch windows lasted 20.5 and 32.4 minutes and overlapped briefly. The native session showed 69 coordinator call records over roughly 51 minutes, with 13,637,965 cumulative input and 214,975 output tokens. Repeated context can count many times. Those records do not establish total swarm usage or billed cost.

The successful Professor call took about 5½ minutes and reported 471 input and 14,939 output tokens, including 12,243 reasoning tokens. At the [model's standard rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra) used for this run, the estimate is **$0.60** for that call alone. The $12 authorization and $6.72 reservation were ceilings. The surrounding worker requests separately reported 14,071 input and 90,882 output tokens where known.

This was an exploratory study on a public question. The Professor received a focused packet containing previous work, and the council received human corrections during the continuation. Native project memory was not independently excluded. No equal-budget ranking, novelty claim or verified solution follows. The native session and exceptional retry were operator-managed. The released Platform command supports read-only discovery.
