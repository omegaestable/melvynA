# Implementation checks · 25 December 2026

## General solver · live project controls

On 25 December the direct project catalog listed Inkling 2 Small, DeepSeek V4.1 Flash, GLM 5.4 and Kimi K3.1 Pro, plus two unassigned models. GLM 5.3 was absent. The project owner confirmed 5.4 for blind review. The [reference](https://os.openmathmodel.org/v1/doc) and OpenAPI paths for models and chat completions were checked. These controls used text at high effort. No new worker was added.

The [paired control](../examples/olympiad/README.md) exercised the general solver. The first two attempts used extended research with a final explanation. The swapped pair used the shorter solve entry point after a typesetting prompt change. Thus this checks behavior, without establishing a controlled model ranking.

| Question | Author | Journal | Outcome |
| --- | --- | --- | --- |
| IMO 1988 P6 | DeepSeek | `9ef5b764824f4469` | Descent, two passes |
| Shifted | Inkling | `8a30b63ece7b4f86` | Counterexample, two passes |
| IMO 1988 P6 | Inkling | `834ab3987484409d` | Descent, two passes |
| Shifted | DeepSeek | `53cee8e481754d6d` | Counterexample, two passes |

The local checker verified four distinct cells, the expected directions and identical blind packets. Inspection confirmed both descents preserve a positive integer pair with smaller sum, and both shifted answers give quotient two. All four succeeded on draft one. The live data therefore say nothing about repair effectiveness. The problem is public and recall is possible. These are model-reviewed arguments with a separate assistant check. No human grades or Lean certificates were obtained. Raw TeX included undeclared environments or wrappers in several runs. Compilation was not tested.

The 22 completed project calls reported 19,405 input tokens and 65,398 output tokens. No OpenAI or Platform calls were made for the controls. Project billing is unknown.

## Earlier campaigns and scope

The previous Erdős 200 campaign `77e3473ccb424ba2` recorded 1,762 requests across 29 journals, 46 author calls and zero repair calls. Its 49 job records comprised 46 partial and three blocked results. The previous live collaborative First Proof run `7abc9b7c3f5d4213` recorded two candidate proofs, 22 partial, three disputed and three blocked. These runs predate the shared solver. Neither supplies a human correctness score. No new live long campaign was launched.

## Historical collaborative First Proof rehearsal

Live read-only discovery found the direct workers, DeepSeek Ultramath guidance, GPT-6.2 Sol and GPT-6.3 Astra. The seven-hour preview verified all 30 statements. The scripted full rehearsal used those inputs in three concurrent queues with temporary journals. It checked that each case produced one manuscript with two independent reports, both teams entered the common synthesis, and resuming did not repeat the 30 simulated Professor consultations. The fixture deliberately supplied qualifying blockers for all cases. Real escalation frequency is unknown.

A separate integration fixture traced the native synthesis into drafting, Sol findings into the Professor request, and identical anonymous manuscript packets into both reviews. These were simulated provider responses. In the current rehearsal the scripted writers deliberately return partial work. The expected result is 30 blanks and zero submitted papers. A separate joint council fixture exercises a partial draft, a rejected full draft and a corrected revision with fresh reviews.

## First Proof replay and native synthesis

Offline verification passed all 190 pytest cases, Ruff lint and formatting, and the six-hour preview with optional synthesis. The four pinned backlog receipt hashes matched their local source journal. The finite checks include the prime progression 5, 11, 17, 23 with step 6, which refutes the proposed lower bound of 2 for the 2-adic valuation of the step. The finite-region counting estimate remains open.

**Full Batch 3 Problem 5, public replay, awaiting human grading.** The frozen statement SHA-256 was `af99c8c37645bc25613d3bbcc7862c98d472095d20a8b3460b948beea1a332a5`. The pinned importer supplied only the question. Direct workers used low effort, no tools and no paid OpenAI roles. The four controls were two independent calls per author. The paired workflow had two opening roles per side, a Kimi postdoc per side, separate tests, authors and blind referees. These are engineering diagnostics with different budgets and prompts.

| Arm | Local ID | Visible completions | Known input / output tokens | Elapsed |
| --- | --- | --- | --- | --- |
| Samples | `d0e82ef867c447d1` | 1/4 | 608 / 50,788 | 169 s |
| Paired | `6b0b028c3f26464d` | 15/18 | 37,815 / 102,769 | 429 s |
| Native exploration | `bb3f910dcb1c41f2` | 0/4 mathematical answers | at least 71,708 / 30,286 | 424–425 s |
| Native synthesis | `677f87b1294245c5` | 1 coordinator answer | 23,664 / 8,918 | 243 s observation window |
| Independent reconstruction | `69dd744989654e00` | 1/1 | 3,401 / 1,112 | 10 s |

The single visible baseline asserted a false general implication. Both council drafts were explicitly partial. Two independent reports passed the quotient-hyperfield lemma. Two flagged the second manuscript's zero-variable argument. A zero summand alone does not imply that a hypersum contains zero. For example, when x vanishes the premise gives z = −y by uniqueness of the inverse, so the two remaining cubes are also inverses. The restricted quotient result already has a [local example](../examples/quotient/README.md). No new verified research lemma, human score, Lean build or defensible cost per breakthrough follows.

The [official report, Table 2 and §5.5](https://hexagonmath.org/pdf/2610.00244v1) gives GPT-6 Astra, Siege, ProofCouncil and MerLean each 1.00 on this item. The correct solutions used a counterexample. ProofCouncil reached 9/10 and direct Astra 7/10 overall. The systems had different tools, budgets and disclosure conditions. The local replay cannot support a leaderboard score.

The native wave used a new private project and four sessions. Only one coordinator reported a member start, with DeepSeek at max. Its acknowledgement arrived with a completed coordinator turn while the member continued. After full stop requests, history showed three interruptions and one swarm end. No expansion to eight or sixteen was justified. A separate private high-effort synthesis and stateless Inkling check received the same three available claim cards from the in-progress run, packet `38ffe7378fa671d8fad6275a89d4ac4d56aa68fd884a2abd216bd0cf98fc3213`. Both identified unsupported cancellation. The checker repeated the zero-case error. No subagent start was observed in synthesis. The initial observer waited until timeout even after the visible reply. The updated observer recognizes the actual turn event and distinguishes background work. This change and the later balanced card selector were checked offline. The completed-run selector packed 10,722 bytes including the question from 24,579 bytes of eligible successful notes, with both teams represented.

The team-wide usage window moved from $0 to approximately $0.224 during observation. Per-run pricing and incomplete member usage are unknown. No OpenAI calls, publication or six-hour campaign were initiated. Next test a pre-registered, resource-matched set with independent human grading, including whether one repair and two fresh reports improve a disputed partial.

## Earlier checks · 23 December 2026

## Continuous research campaigns · offline

This checkout exercised the original private journals read-only and wrote simulation evidence to pytest temporary directories. The historical dashboard reconstructed 1,037 requests, one task-bearing Professor answer, $29.304 reserved and the recorded handoff failure. No live discovery, paid inference, publication or Lean build was performed for this upgrade.

| Acceptance checks | Evidence |
| --- | --- |
| 1, 12 · complete oversized handoff and historical regression | [Adaptive handoff tests](../tests/test_adaptive_handoff.py) replay the exact Kimi packet from run `58d59549596148f9`. Legacy accounting needed 38,324 bytes against 32,000. The canonical request measures 38,303 bytes. The historical Kimi window leaves a conservative 1,023,296 bytes after output and framing. Both student arguments, the full weighted brief and Sol audit survive. Larger synthetic examples also exercise reversible lemma partitions. |
| 2–4 · persistent tasks, student improvement and two interventions | [Director tests](../tests/test_director.py) reopen serialized state and SQLite journals at two interruptions, verify the next dossier includes the previous assignment, Sol and a stronger student result, and check two distinct completed consultations. The two exchanges reserve $24.336 in simulation. |
| 5–6 · recovery and duplicate protection | [Director](../tests/test_director.py), [handoff](../tests/test_adaptive_handoff.py) and [swarm](../tests/test_swarm.py) fixtures exercise a second journal seeking the same consultation, unknown billing, interrupted streams, empty or malformed answers, HTTP 524, timeout, overflow, worker reassignment and a concurrent panel during a pending paid call. Recording a billing reference leaves the original dispatch locked. |
| 7, 11 · invalidation and inheritance | [Theory tests](../tests/test_theory.py) check transitive staleness, corrected replacements, sibling imports, family isolation, three original assignments, seven subsequent outcomes and finite exact-rational approximation values. The two private-journal regression tests require the local historical evidence. |
| 8–9 · blind review of partial work | [Scope tests](../tests/test_swarm.py) and [exchange tests](../tests/test_adaptive_handoff.py) check identical anonymous review payloads, separate families and standalone passes that leave the full conjecture open. |
| 10 · scaled rotation | [Swarm simulation](../tests/test_swarm.py) executed 1,500 student assignments, 40 Kimi assignments and 160 reviews across 20 pairs. Peak concurrency was within the asserted 32–48 range. No OpenAI reservation was made by those panels. Paid limits are tested separately in the director fixtures. |
| 13 · regression suite | Run `.\.venv\Scripts\python.exe -m pytest -q`, `.\.venv\Scripts\ruff.exe check` and `.\.venv\Scripts\ruff.exe format --check`. The full local run passed 186 tests, including both private-journal regressions. |

These are orchestration and finite-instance checks. Actual provider throughput, prices, paid context metadata and the correctness and novelty of the weighted reduction remain unverified. The next mathematical test is an independent derivation of the support deletion and the tail bound at the regime change, followed by a signed estimate on actual positive endpoints. See the [research program](erdos-200-weighted-program.md) for hypotheses and provenance.

## Connected research runner · offline

The full offline suite passed 118 tests with `python -m pytest -q`. Ruff lint and formatting checks passed. The [collaboration fixtures](../tests/test_collaboration.py) use scripted agents and mock HTTP responses. They check that a derivation survives across panels and into Sol, that the second Sol response reaches Kimi, and that a fresh question and worker results reach the next Professor request after exhaustion. They also exercise duplicate reassignment, missing task coverage, oversized notes, a cut stream and an HTTP 524 with unknown usage. The repair author now receives the current brief. Reviewers remain isolated.

These checks establish packet routing and accounting behavior only. There was no live discovery, inference, spend, publication or Lean run for this change. The gateway's behavior under long streaming calls remains unmeasured. A useful next authorized test is to inspect one connected run for a cited Kimi or Sol result that another postdoc independently strengthens, and compare the saved usage with the provider receipt.

## Collaborative Erdős 200 experiment

**Unresolved.** For the longest prime progression below $N$, the teams recovered $L(N)\le(1+o(1))\log N$. They did not establish the requested little-o bound or its negation. The [strongest working construction](erdos-200-rough-extension.md) extends the [first construction](erdos-200-rough.md) and complements a [periodic sieve bound](erdos-200-barrier.md). The progression terms survive a superlinear small-prime cutoff. They can still be composite. None of these results has a human grade or a novelty assessment.

Council `3e7ecfd2c16b4f7e` and its continuations `b469570aee2b4ef7` and `b75a6a3c4c7c4378` completed 200 student assignments, ten Kimi postdocs and 13 of 20 independent reviews. Seven GLM seats remained unavailable. All ten drafts were partial. Recovery carried forward completed seats and preserved the original receipts. The scheduler now applies short rate limits per model. Quota and credential failures still halt the run.

Twenty-four Sol xhigh assignments ran in four groups of 8, 8, 4 and 4. Later groups received selected mathematical handoffs, including Kimi findings and Sol proofs. The last group received the historical Professor tasks from `d754751320474e40`. New research run `f0e68017ade14754` had two complete student routes and a Kimi blocker. The first two Professor requests exhausted their reasoning budgets without visible answers. The third returned HTTP 524 after 1,800 seconds. The time reserve closed the run before a fourth request. No new Professor advice reached workers. The final triangle counts in audits `e7d5f6cd1be8444a` and `5f38eaf85f5f479d` remain disputed. The next test is to derive the fixed-start estimates with explicit dependence on the starting residue and the incomplete final interval.

Sol reported 78,861 input and 325,187 output tokens. The first two Professor calls reported 1,860 input and 98,304 output tokens together. Standard short-context rates imply $7.36 known estimated usage. The timed-out request has unknown usage and a separate $8.192 reservation. Neither figure is an invoice. The session ceiling was $50. Open Math OS team windows reset during the experiment.

## Sol counterexample and a separate hints-only comparison

**Batch 3, Problem 5 has a negative answer.** The [proof](hyperfield-counterexample.md) uses a countable difference set to construct a hyperfield. Four parallel GPT-6.2 Sol xhigh postdocs returned manuscripts. Assignment 2 (zero-based) produced the geometric proof. Both blind reviewers passed the identical candidate in `9952698517524ffb`. The other three manuscripts have not been certified. The [offline plan](protocols.md#parallel-sol-postdocs-for-the-hyperfield-experiment) reproduced all four live request bodies exactly. The host checked the difference construction and the associativity cases and tested the seed. No formal proof, human grade or claim of independence from possible training exposure is implied.

**Separate worker comparison.** Fresh run `5bd7062ac2be4136` exhausted the opening budgets and ended partial. Continuing the two frozen F workshop notes led to BLOCKED in `560428eb56874753`, where the previous research lock prevented dispatch. A fresh assessment of the identical request in `5b665ce211e44697` returned CONTINUE and the worker draft exhausted its budget. Both assessments identified the same final cancellation gap. The explicitly authorized comparison `f5aae4d678344201` recovered the first receipt without another Kimi request. It preserved the earlier research lock and used one separate hints-only reservation. Sol's answer stayed out of all these packets.

The Professor suggested cutting the cycle twice. Two students, Kimi and the author received the advice. They established two nonempty intersections without a common witness. The suggested finite search was not executed. All eight new calls completed, both blind reviewers reported GAP and the manuscript remained partial. These are separate assisted trials with different inputs and roles, not a controlled model ranking.

**Usage.** Sol used 1,374 input and 36,824 output tokens across four calls. The single maximum-effort Professor call used 700 input and 23,008 output tokens in 550 seconds. At [standard short-context rates](https://developers.openai.com/api/docs/pricing) the combined estimate is $1.296908 against $12 authorized. The Open Math OS team meters moved from $2.090126192 to $2.466539664. These are team-wide readings. Final invoices were not checked.

## Fresh hyperfield council · 200 students

The [expanded profile](protocols.md#200-assignment-council) dispatched 200 student assignments, ten Kimi postdocs and 20 blind reviews in 1,411 seconds. All returned IDs matched. All 190 initial and follow-up specialist calls completed. DeepSeek supplied five drafts and Inkling two. Three Inkling drafts and one GLM review exhausted their output allowances without visible text. All ten Kimi attempts completed. Median dispatch durations were 87.93 seconds for Kimi, 145.36 for DeepSeek drafts and 236.61 for Inkling drafts, including incomplete calls. Three Kimi slots were available. No Sol, OpenAI inference, external search, prior answers or automatic retries were used.

The two review packets matched within every panel. All 19 completed reports found gaps. Nine panels were partial, including one with an incomplete review pair. Panel 08's claimed proof inferred membership in a subset from membership in a superset. No human grades were received. Known usage was 734,155 input and 854,978 output tokens. The team-wide five-hour and weekly meters each rose from USD 0.593827484 to USD 2.090126192 against limits of USD 500. The difference cannot be attributed exclusively to this run.

**Four-element check.** Panel 05's constructor and synthesizer reduced the addition table to two cells. The host [exhaustive check](../tests/test_four_element_hyperfields.py) completes that case independently. The three nonzero elements form a cyclic group generated by $g$. Since $-1$ has order dividing two, it equals $1$. Thus $1\boxplus1$ contains zero and may include any subset of the three units. The nonempty $1\boxplus g$ excludes zero. Commutativity and scaling determine all other entries, yielding $8\cdot7=56$ possibilities. Nine labeled tables pass the axioms and all 252 eligible ordered triples satisfy the cubic conclusion. This excludes four-element counterexamples only. No novelty claim is made. A next test is to parameterize five-element tables, allowing both possible values of $-1$ in the cyclic group of order four.

## First Proof workshop and one advisory consultation

The [mathematical record](workshop.md) gives the counterexamples, credit, surviving claims, reference comparison and next test. These are live Open Math OS results on public material. No human grades were entered.

| Run | Calls | Complete | Known input | Known output | Dispatch span |
| --- | ---: | ---: | ---: | ---: | ---: |
| Workshop v7, Batch 3 Problems 5 and 8 | 32 | 26 | 88,434 | 212,811 | 934 s |
| Separate audit of hyperfield F | 2 | 2 | 9,170 | 11,788 | 66 s |
| Separate audit of entropy F | 2 | 1 | 4,977 | 1,208 | 126 s |
| Separate entropy R continuation, including one Professor call | 9 | 9 | 40,192 | 64,586 | 949 s |

Workshop manifest SHA-256 `d59e160c83fbf7fcb423f37e8cbf4ebbcc37a4715018dce5adc9a9fe6b5bc5b1`. Five generations hit the output limit. The DeepSeek strategy's companion on Problem 5 and the Inkling draft on Problem 8 had visible fragments. Neither DeepSeek draft nor GLM's first review of hyperfield F had visible text. GLM's entropy F review returned HTTP 524 in both the workshop and the separate audit. Those two calls have unknown usage. No automatic retries or additional workers were used.

In the continuation Kimi confirmed the obstruction. The one maximum-effort advisory request took 506 seconds and reported 835 input and 18,681 output tokens including 16,776 reasoning tokens. The reservation was $4.44416 of a $12 ceiling at conservative input/output bounds of $16/$60 per million and a 65,536 output cap. The standard short-context [API rates](https://developers.openai.com/api/docs/pricing) of $8/$40 imply an estimate of $0.75392 for the receipt. Actual charges and Open Math OS quota cost are unknown. Verification of the request bodies found the complete advice in both student requests, the next postdoc request and the draft request. The two review packets were identical and excluded those notes.

All four journals passed integrity checks. All seven pairs of review requests contained the same question and manuscript within each pair, including the two pairs with a missing response. The v8 budget and shorter prompts were tested offline and the plan was regenerated against live discovery. The full v8 workflow has not run live. The recovered reviews are separate from the frozen v7 experiment. The offline suite passed 101 tests. Ruff checks and the offline source and wheel builds passed. No model-generated program, Lean check, Platform operation or external publication was performed in this session.

## Earlier checks · 21 December 2026

## DeepSeek worker rotation and GLM blind review

Version 6 promotes DeepSeek V4.1 Flash to the rotating worker seat alongside Inkling. GLM is reserved for blind review. No IDs, modalities or effort choices changed. Kimi remains the hard-mathematics postdoc. The earlier results below use the previous assignments.

The live Erdős 200 counting study retrieved three arXiv leads. DeepSeek exhausted its literature allowance without visible text, then delivered both routes and a partial draft. Kimi confirmed the obstruction. Inkling and GLM independently returned GAP on identical manuscript packets. The worker receipts reported 28,357 input and 108,514 output tokens.

The first maximum-effort Professor request ended at the 360-second client limit with unknown usage. A separately authorized call without a client timeout delivered four tasks, reporting 731 input and 24,826 output tokens. Each call had a $6.72 ceiling at the configured rates. Actual charges are unknown. The subsequent 200-assignment council launched from the verified task list, with five matched pairs and no further Professor allowance. This launch does not establish a complete run or a mathematical solution.

The offline suite passed 94 tests. The nine council tests passed again after adding task dependencies and a final synthesis pair. Tests cover model identity, the qualified blocker, role-specific handoffs and reviewer isolation.

## DeepSeek referee and expanded council

This profile supersedes the four-model recovery below. The first live run on [Erdős Problem 200](https://www.erdosproblems.com/200) after that recovery delivered seven of eight calls. Muse failed with HTTP 503, leaving the partial manuscript with one review. A fresh Model API check confirmed DeepSeek V4.1 Flash 1214 supports text and low effort. On two separate, anonymous control packets it returned GAP for the missed equality case and PASS for the correct proof. Both returned model IDs matched. The two controls reported 867 input and 1,713 output tokens together. They are separate from the council.

The expanded council pairs ten panels across five mathematical approaches. Each panel includes 16 specialists, one hard-math postdoc, an author and two blind reviews. The [runner](protocols.md#200-assignment-council) describes the rotation. This literature-enabled run is separate from the closed-book benchmark and from the earlier run with Muse.

**Live Erdős 200 council.** All 200 assignments had recorded outcomes. In 1,325 seconds the council dispatched 123 requests and received 113 complete responses. GLM's cooldown skipped 77 assignments. All successful responses matched their assigned IDs. The council used no Professor calls and no retries. Known usage was 339,862 input and 220,693 output tokens. Usage for the ten gateway errors and actual monetary cost are unknown.

| Model | Assigned | Dispatched | Complete | HTTP 502 | HTTP 503 | Skipped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inkling 2 Small | 90 | 90 | 90 | 0 | 0 | 0 |
| GLM 5.3 | 90 | 13 | 3 | 3 | 7 | 77 |
| Kimi K3.1 Pro | 10 | 10 | 10 | 0 | 0 | 0 |
| DeepSeek V4.1 Flash | 10 | 10 | 10 | 0 | 0 | 0 |

No initial matched pair had two responses, so the run cannot support a paired quality comparison. A single arXiv search returned three unverified leads. Only the five dispatched literature seats received them. Kimi completed all ten postdoc assignments. DeepSeek completed five reviews in each referee role. Seven panels had drafts and three had only working notes. Six panels received two independent reports on identical anonymous packets. Four received one report. All 16 reports found a gap and all ten results remained partial.

**Offline verification.** All 91 tests, Ruff lint and formatting checks, and the source and wheel builds passed. A regression test simulates an upstream outage followed by recovery. Future runs allow one wait of up to 60 seconds per panel before skipping specialists during a cooldown. This change came after launch and has only been tested offline.

## Four-model recovery

The local live journals reviewed before this change contained 30 GLM and 22 Muse receipts marked `http_503`. Five experimental IDs accounted for another 15 entries marked `credential`. The CLI had accepted these IDs while the inference client rejected them locally. The scheduler now distinguishes configuration failures from credential failures. Historical receipts remain unchanged.

**Discovery and search.** The official reference and OpenAPI document were accessible at API v0.72.3. Project discovery returned ten IDs including the four [approved models](open-math-os.md#project-assignments). Their advertised input modalities and reasoning choices were unchanged. A planning-only council invocation assigned 100 seats. A public arXiv lookup for `ti:pythagorean` returned three unverified metadata records. These checks used no model generations, Platform requests or Professor calls.

**Offline verification.** On Python 3.12.10, all 87 tests passed with `python -m pytest -q`. Ruff lint and formatting checks passed. The offline demo accepted the correct argument and disputed the flawed one. Both source and wheel builds passed. Mock transports covered gateway failures, recovery after cooldown, retry replay, a failed search, a truncated draft, independent reviews and bounded handoffs. The closed-book pilot remains separate from literature-enabled research.

**Subsequent live check.** The Erdős 200 run described above tested inference. A single review cannot close the claim.

## Follow-up · 100 rotated assignments

The initial retirement excluded Kimi from all live work. The current postdoc profile restores it for hard mathematics only. The historical 100 assignments below predate paired prompts and availability controls. See the [v1 comparison](comparison.md) for the subsequent live study and its limitations.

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
