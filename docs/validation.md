# Implementation checks · 21 December 2026

## Follow-up · 100 rotated assignments

The initial retirement excluded Kimi from all live work. The current postdoc profile restores it for hard mathematics only. The original 100 assignments below predate paired prompts and the availability controls. The revised profile has been tested offline. Its live availability and mathematical quality remain unmeasured.

The separate live run used ten panels, ten seats per panel and at most eight concurrent calls. It finished in 361 seconds. All 100 distinct dispatches matched their assignments, with zero Kimi, Professor or Platform calls. The first Muse call returned HTTP 503. GLM and Inkling rotated through the remaining seats. Families alternated between drafting and critique. No manuscript could earn two independent family approvals in that configuration.

| Worker | Attempts | Complete | Incomplete | HTTP errors |
| --- | ---: | ---: | ---: | ---: |
| Inkling | 50 | 39 | 11 | 0 |
| GLM | 49 | 10 | 12 | 27 |
| Muse | 1 | 0 | 0 | 1 |
| Total | 100 | 49 | 23 | 28 |

Known usage was 58,380 input and 240,909 output tokens. Six requests returned 502 and 22 returned 503. Their usage is unknown. Completion measures delivery of visible text, not mathematical correctness.

Panels 1, 2, 3 and 7 returned explicitly partial manuscripts. Six panels lacked a complete draft. Only panel 1 obtained both critique texts, which both found gaps. The [research notes](council.md) retain a two-variable reduction and two independent checks on model claims. Neither full question was solved. These results are separate from the earlier calibration and pilot below.

## What was tested

The local runner used Python 3.12.10 and a locked uv environment on Windows. All **54 offline tests** passed. Ruff checks and the offline source and wheel builds passed. The suite uses synthetic credentials, an HTTP mock transport, temporary journals, scripted worker outputs and a stub for the isolated Lean revision path. It exercises the full 36-request workflow, a compact 24-request block and the three-request quick profile. These fixtures test orchestration, without measuring a model's mathematical ability.

- The [worked control](../examples/squares/README.md) covers the inequality and the equality case. The offline demo rejects an edited fixture, replays two reports per proof and checks 289 integer pairs, including 17 equalities.
- Lean 4.29.1 checked the hand-written [two real-variable theorems](../examples/squares/Squares.lean) with the existing prebuilt mathlib checkout at `5e932f97dd25535344f80f9dd8da3aab83df0fe6`. Both axiom audits listed `propext`, `Classical.choice` and `Quot.sound`. This used the installed trusted compiler with its library search path set explicitly. A fresh dependency build was not tested.
- Lean also verified `QuotientExample.lift_zero` and `QuotientExample.quotient_cubic` in an independently written [restricted result for quotient hyperfields](../examples/quotient/README.md). Both used only the same three standard axioms. A separate finite addition-table check covered 4,721 ordered triples across 15 quotients, including 586 zero-sum triples. Those files were never provided to workers. This does not settle the unrestricted First Proof question.
- Docker and pinned execution images were unavailable. The generated-program path refused host execution. End-to-end container execution for Python, TeX and Lean and independent Lean target comparison remain unverified.
- An arXiv metadata query returned two leads marked unverified. The source and notation controls test local matching, hypothesis checks and lexical reversibility. No external mathematical claim was accepted from metadata.
- The fixed Professor adapter was exercised through mocked requests only. No OpenAI or Platform API request was sent. No external posting, PR or merge occurred.

## Live Open Math OS calibration

The project exposed exactly the four [approved worker IDs](open-math-os.md#project-assignments). Calibration used 10 of 10 permitted inference requests. Each request allowed 2,048 output tokens.

| Task | Attempts | Observed result |
| --- | ---: | --- |
| False cancellation, provider defaults | 4 | Kimi and Inkling supplied integer counterexamples checked by exact arithmetic. GLM and Muse returned HTTP 503. |
| Equivalent cancellation problem, low effort | 2 | GLM supplied a valid witness. Muse again returned HTTP 503. |
| Even-power implications, Muse at medium and high effort | 2 | Both requests returned HTTP 503. Service availability is unresolved. |
| Blind audit of the flawed squares proof, low effort | 2 | GLM returned `invalid` and Inkling `gap`. Both identified division by zero at equality, retained the strict inequality off the diagonal and supplied the identity needed to repair the argument. |

The five successful replies reported 1,079 input and 3,125 output tokens. Usage for the five service errors is unknown. No price or remaining team quota was inferred. The failed requests count against the approved limit.

## First Proof replay

The importer verified all four pinned source hashes, applied the single correction to Batch 3 Problem 10 and recovered ten distinct Batch 3 statements and Community C4. Only C4 and Batch 3 Problem 5 were selected. The latter lost its broken outer environment and label. All three repeated product terms were retained. No solution file, external tool, Professor message or cross-arm answer went into a solver's context.

Both experiments use seed `20261221` and the [three-family design](evaluation.md). Kimi and Inkling each have one one-shot arm and one council arm per case. Each council samples two fresh approaches from the author family. GLM and the other author family hold the two independent review seats. This is a comparison of teams. Muse was excluded before assignments were frozen because of the four service errors.

### Initial block · provider defaults

Manifest SHA-256 `8e68aba7bf8e6373e48064e060bbea6c7f5ae156f655023583ad9511c17dab58`.

All 12 dispatched requests reached 8,192 output tokens with no visible answer. The four one-shot calls ended incomplete. All eight initial route calls ended incomplete, so none of the four councils reached drafting. The runner left all eight arms blocked. This pass produced no manuscript for grading.

| Worker | Requests | Known input | Known output | Visible completions |
| --- | ---: | ---: | ---: | ---: |
| Kimi | 6 | 2,562 | 49,152 | 0 |
| Inkling | 6 | 2,395 | 49,152 | 0 |

The requests spanned 1,103 seconds. Kimi attributed its entire output allowance to reasoning. Inkling did not report that breakdown. The absence of a final answer says little about either model's mathematical ability.

### Exploratory block · low effort

Manifest SHA-256 `9cd7949e2f289870533e3519f243a80dacb946b2dc309f7b343b8a8f9a28cc8e`.

The first block left at most 24 of the authorized 36 pilot requests. The second manifest used a common low effort, the same cases, initial assignments, prompts and per-request limits, and no repair round. It was frozen before starting the second block. Its 21 requests took 1,443 seconds and reported 26,823 input and 96,682 output tokens. Fifteen calls completed, five ended incomplete and one returned HTTP 503.

| Question | Kimi one-shot | Inkling one-shot | F · Kimi council | R · Inkling council |
| --- | --- | --- | --- | --- |
| Community C4 | No visible answer | No visible answer | Invalid tree lemma identified. Other review truncated. | Explicit partial reduction. Both reviewers reported the missing estimate. |
| Batch 3 Problem 5 | Manuscript, unreviewed | No visible answer | Invalid inclusion argument identified. Other review returned HTTP 503. | One initial approach survived. The other yielded no answer. No draft. |

Four manuscripts entered the blind export. None qualified as a double-reviewed proof of a full question. **No human grades were received.** A lone negative report suffices to withhold approval. The two incomplete review pairs appear as `unreviewed` in the machine records with the completed objections preserved. The [graph counterexample and conditional reduction](../examples/graph-audit/README.md) isolate the distinction between an invalid proposed lemma and the original question. In the hyperfield draft, membership in a larger set does not imply membership in its subset. Expanding a product of two hypersums also requires more than one-sided distributivity.

### Focused diagnostic · restricted quotient case

Manifest SHA-256 `65060c51c916257da0ff536521e970fd39a1edf32a3b075b4da78734dd7fdef2`.

The final three calls tested a shorter workflow on the **restricted** quotient-hyperfield question. The curator supplied the definition and narrowed the scope. Inkling drafted in 29.7 seconds, then GLM and Kimi reviewed in parallel in 12.2 and 27.1 seconds. Both passed the same manuscript. Wall time was 56.8 seconds, with 4,132 input and 6,228 output tokens. Its representative-lifting argument agrees with the independently written Lean proof. The Lean compiler checked that reference formalization, not the model's prose. This diagnostic is excluded from the full-question score.

### Usage and tuning

Across calibration and the pilot, the local journal recorded **10 + 36 dispatches**, 36,991 known input tokens and 204,339 known output tokens. Six HTTP 503 responses supplied no usage. No retries, pending calls or unapproved worker IDs remained. Cached and reasoning tokens are subsets of those totals. The authenticated web interface displayed 100% weekly model quota left at the final check. The whole-percentage display gives no exact balance or billing information.

During the low-effort full-question block, median generation times including incomplete generations were 130.8 seconds for Kimi, 34.1 for Inkling and 46.0 for GLM (two responses with usage). Provider-default generations had exhausted the output cap on both models tested. New CLI runs prefer low effort and quick research defaults to Inkling. New benchmark plans can overlap independent arms, defaulting to four requests in flight. This four-way cap was verified with a mocked transport. The two full-question live blocks ran with a cap of two each. No speedup estimate for full problems follows from the easier diagnostic.

The first release tracks the main claim automatically and preserves intermediate attempts. It does not automatically prove a decomposition into independently checked sublemmas, establish novelty or replace mathematical review. A useful next experiment is to freeze the same collection of short, independently checkable lemmas and compare latency, defect detection and correct completions at matched budgets.
