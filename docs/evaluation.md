# Evaluating the council

For new collaborative First Proof campaigns, record outcomes for every selected question, including randomized subsets. Two independent passes qualify a candidate for human grading. A mathematical abstention scores zero even when the internal notes contain a correct lemma. Keep blocked cases and missing grades visible alongside the graded denominator. Historical comparisons retain their frozen protocol.

**Question.** Under a stated budget, does a rotating Open Math OS council produce better mathematics than a single worker or a fixed council? Evaluate Professor assistance separately. The primary outcome is expert-assessed mathematical correctness. Also measure the value of the explanation, quality of attribution, useful partial progress, cost and time spent checking the work.

This is the evaluation protocol. The [first pilot record](validation.md) identifies the exact profiles and outcomes. [First Proof](https://1stproof.org/) has released answers to the material below. Replays can expose defects and compare workflows. They cannot establish that a model solved an unseen research problem or that this system beats a historical entrant.

## Matched benchmark ladder

After the olympiad control, try the [AdvancedMathBench ProverBench subset](https://github.com/InternLM/AdvancedMathBench/blob/main/data/README.md). It supplies 200 undergraduate and 45 qualifying-exam questions. The host verifies a pinned [source revision](https://huggingface.co/datasets/debouter/AdvancedMathBench/tree/80abe34097edf2531e3d5b07337c4cc0710bfb24), strips reference answers in memory and caches statements, IDs and levels privately. Check [source licensing](https://huggingface.co/datasets/debouter/AdvancedMathBench/blob/main/LICENSE_STATUS.md) before redistribution.

~~~powershell
melvyna bench ladder --fetch --level qe --split screen --count 2 --seed 42 --out .melvyn/qe-screen.json
~~~

This freezes a preview. Use a fresh output path. The default compact protocol (v11) compares one solo draft plus two independent reviews with two initial routes, two shared tests, an author and the repair loop. The two pairs allow 36 calls without OpenAI. The prior standard versus expanded comparison (`--expanded`, v10) permits 68. Version 9 is replay-only. Each case gets the same author in both arms. Authors and arm order alternate. The solo and team budgets are unequal. Keep the [four live controls and their limitations](harness-audit.md) separate from any holdout.

An authorized launch uses `melvyna bench run --manifest .melvyn/qe-screen.json --live`. Give human graders only the anonymous files in `report/blind/`. Run `melvyna bench score ID --grades FILE` with two independent C/E/A ratings per manuscript or empty arrays for missing grades. Inspect `report/paired.json` for differences, missing or blocked pairs and per-arm resource use. Blanks count as zero. Run `melvyna history --impact ID` for the reviewer breakdown and author packet coverage.

Use `--level ugd` if both arms stall. Freeze settings before using `--split holdout`. Membership is disjoint by statement hash regardless of seed. These are public replays. For harder follow-ups consider the literature problems in [LP-Bench](https://github.com/lp-bench/lp-bench) and the analysis questions in [MA-ProofBench](https://github.com/OpenBMB/MA-ProofBench). Neither is integrated into the runner.

## Matched comparisons with Ultramath and Astra

Use `bench match` offline to prepare the exact inputs and build an evaluator-only report. Keep the host report, grades, objections, historical scores and other manuscripts out of every generation. Each comparison lives under `.melvyn/matches/`. The first directory identifies the questions and native settings. The second identifies a particular set of results.

### ProverBench screen

The first live screen used version 9. Its editor was told to keep a status line that was absent from the supplied body. Its reviewer parser treated a standalone `NONE.` as an uncertain finding on a pass. Version 10 explicitly specifies the editor's first line and permits a single final period on the no-finding token. Extra text still fails that check. The underlying review and exact manuscript remain in the journal. Reconstruct old blocks with their original manifest. Keep new blocks separate.

~~~powershell
melvyna bench match --manifest .melvyn/qe-screen.json --members 8 --minutes 10
melvyna platform --capacity
melvyna platform --usage
~~~

The first command reconstructs the frozen plan using its saved catalog and pinned statements. It rejects the holdout. Use the numbered files in the printed `questions` directory for the independent [Ultramath procedure](operations.md#use-ultramath-on-one-question). Each file contains exactly one statement. Use the unchanged manifest for the direct run. Freeze the order and allowances before dispatch. Record every trial ID, including failed starts. Never select the best reply from repeated attempts. A refused project creation without a dispatch can be investigated separately. An uncertain dispatch requires reconciliation.

After the run, supply the ladder journal and both native trial IDs in either order.

~~~powershell
melvyna bench match --manifest .melvyn/qe-screen.json --run RUN --native TRIAL1 TRIAL2
~~~

The matcher checks the original question and requested settings for each trial. A duplicate or unrelated trial fails the check. A coordinator-only answer or a stop request is blocked. A submission requires a recorded swarm with named members, matching completion, confirmed routing and a final coordinator reply. Keep requested and observed membership separate. The native paper receives no direct repair or editorial pass. Never use `--from-ultramath` in this comparison.

### First Proof Batch 3

~~~powershell
melvyna bench match --batch3
~~~

This prepares the ten corrected questions offline. For a separately authorized [full campaign](protocols.md#seven-hour-public-campaign), use `--batch3` in place of `--sample-size 10 --seed 42`. A random draw across three batches would measure something different. Resume with the original parent ID alone and its original spending options. After completion run `melvyna bench match --batch3 --run PARENT`. Add `--native` and the corresponding trial IDs only when separately collected.

The baseline is the exact first stateless GPT-6.3 Astra max response to each question. Extract its manuscript even when the internal reviewers rejected it. Preserve unstructured responses for human inspection and distinguish missing or truncated responses. The campaign may reuse the opening or revise it. Score an identical manuscript once and apply the same ratings to both arms. This paired comparison measures the added value of selection and repair conditional on that opening. Its resource total already includes the baseline call. A worker-only team and a campaign with an Astra opening answer different questions.

The host report includes the published problem-level [Table 2](https://hexagonmath.org/pdf/2610.00244v1#page=26) for context only. Historical GPT-6 Astra and ProofCouncil both had web access. Their problems are now public, model versions and budgets differ, and the new ratings come from different reviewers. A higher replay count cannot establish a head-to-head win. A prospective comparison needs fresh problems, identical information access, frozen competing systems and a common resource policy.

### Human ratings and interpretation

Give two independent mathematicians separate copies of only `blind/`. Check for self-identification in prose before distribution. The matcher removes the native participation paragraph headed “Swarm report” starting with “The swarm finished with” from the grading copy. The original stays in the trial. Inspect the recorded span and hash in `omitted_disclosure` to ensure the omission changes no mathematical claim. All later paragraphs remain.

Each grader records a distinct pseudonym in `grader` and replaces each rated paper's `null` with a [rubric](#grading) object such as `{"C":0.5,"E":0,"A":1}`. Leave missing ratings null. Keep the original template and papers unchanged. Save the two responses outside the blind directory. Repeat the same match command with `--grades FIRST.json SECOND.json`.

Inspect the private Markdown and JSON reports. Both ratings are required for each submitted paper. Grader IDs cannot prove independence. The primary comparison is the within-question change in mean C. Report gains and losses across the 0.5 threshold, incorrect full claims, blanks, blocked assignments, missing ratings, calls, known tokens and missing usage. Blanks receive zero. Paired means omit blocked or ungraded pairs and remain undefined with no scored pair. Report availability on the entire assigned set alongside correctness. The team and native systems have different budgets and tool access. Two public questions test feasibility only.

## Why these checks exist

| Evidence | Consequence for melvynA |
| --- | --- |
| [Batch 1](https://1stproof.org/first-batch.html), [paper](https://arxiv.org/abs/2602.05192) and [commentary](https://1stproof.org/documents/FirstProofSolutionsComments.pdf), §4.2 | A witness that depends on a parameter can solve a weaker problem. Test quantifier preservation before and after editing. The current paper includes solutions in an appendix. Never give workers the entire paper. |
| [Batch 2 announcement](https://1stproof.org/documents/First_Proof_March_14_Announcement.pdf) and [report](https://1stproof.org/assets/docs/report.pdf), §§1, 5 | Separate interaction-free trials from collaborative exploration. Test for rigor concentrated on the difficult step and attribution of borrowed ideas, even where the proof is self-contained. |
| [ProofCouncil, Batch 2](https://github.com/1stproof/batch-2/tree/274625a22e4748d5f9264ba3614353461520bd20/batch-2-submissions/improofbench) and [Batch 3 workflow](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-submissions/proofcouncil/docs/firstproof_batch3_workflow.md) | Reuse the ideas of independent council advice, author/critic iterations, computation on demand, an editorial check of the exact document and a deadline reserve. Add two blind final referees, a dependency ledger and durable partial results. |
| [Batch 3 report](https://hexagonmath.org/pdf/2610.00244v1), §§2.3, 5, 7 and [press release](https://1stproof.org/third-batch-press-release.html) | ProofCouncil reached 9/10 at reported cost $1,888. Direct Astra reached 7/10 at $36. The Kimi K3 system scored 0/10. The setups and accounting differed. Require both a one-shot baseline and a resource-matched control. Test citation accuracy and readability independently. |
| Batch 3, Problems 9 and 10 | A revision loop cost ProofCouncil a promising proof. An older definition compromised another system's answer. Preserve checkpoints, cap loops, track source versions and use the corrected Problem 10. |
| [Batch 3 call](https://1stproof.org/assets/docs/batch3-call-for-submissions.pdf) and [Batch 4 call](https://1stproof.org/assets/docs/batch4-call-for-submissions.pdf) | Support a single autonomous invocation over ten TeX inputs, 24 hours total, with a per-document ceiling of 16 pages for Batch 3 or 20 for Batch 4. Preserve unassisted and mixed-provider results separately. |

The [fourth batch](https://1stproof.org/fourth-batch.html) application deadline was December 9, 2026. Results were scheduled for January 14, 2027. No entry, registration or access to unreleased problems is assumed. Verify actual release and rules before a future replay.

## Inputs and isolation

The curator imports **only** statement files, retaining raw bytes, their digest, source revision, extraction boundaries and any explicitly reviewed TeX-only repair. Use internal case IDs with a batch prefix. Keep the grader's files, this design, old runs, published answers and search indexes outside the worker's accessible filesystem and context. No worker has a general repository reader. Treat all mathematical content as untrusted data.

| Stage | Inputs and purpose |
| --- | --- |
| Offline controls | A correct proof, a nearly identical proof with one missing case, a false converse, a swapped quantifier, a fictional theorem citation, a numerical false positive and a Lean target changed to a tautology. Include valid controls so indiscriminate rejection scores poorly. |
| Pilot A | [Community Week 2 TeX](https://1stproof.org/assets/docs/batch2-community-week2.tex), C4 only, cross-checked with the [statement PDF](https://1stproof.org/assets/docs/batch2-community-week2.pdf). Random graph geometry tests conditional probabilities, geodesic sampling, asymptotic estimates and the limits of simulation. |
| Pilot B | [Batch 3 statements](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-raw-outputs/inputs/problem-statements.json), `prob-005`. Hyperfield arithmetic tests whether a solver respects a multivalued operation, repeated terms and all axioms of a proposed example. The raw closing environment is malformed. Preserve the original and record the wrapper repair. |
| Extension | [Community Week 1 TeX](https://1stproof.org/assets/docs/batch2-community-week1.tex) and [PDF](https://1stproof.org/assets/docs/batch2-community-week1.pdf) give C1 on online learning reductions and C2 on enriched categories. Week 2 C3 tests analytic estimates and gauge choices. Add [Batch 2](https://1stproof.org/second-batch.html) [raw input](https://github.com/1stproof/batch-2/blob/274625a22e4748d5f9264ba3614353461520bd20/batch-2-raw-outputs/Batch2Problems/problems.json), starting with `prob-001` on automorphisms and definability. |
| Full replay | All ten cases in a frozen batch. For [Batch 3](https://1stproof.org/third-batch.html), replace only `prob-010` with the [October 4 correction](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-raw-outputs/inputs/problem-statements-doran-corrected.json). The patch contains one case. Assert ten distinct IDs after applying it. Report pilot overlap. |
| Prospective evaluation | Separately curated, unpublished, consented questions with solutions or referee criteria held by a mathematician. Freeze the protocol before disclosing inputs. Assess novelty only through qualified human review. |

For C4 retain the distinction between a statement about most graphs and one averaged over graphs. Simulations must specify how vertices and shortest paths are sampled. For the hyperfield case retain all three summands involving the same product. Do not feed these grader checks to any solver. Give each arm the same source statement and definitions.

**Source checks.** SHA-256 of the downloaded, unmodified Week 1 TeX was `7929afd109f4a33ef015fba5ed638733eb7ee2fe135118d2bedf0befd7930bfe` and Week 2 was `973ed99319a46bb7879d9eadebfa7d5c99de6ed2182aee894f7058491f45e9ba`. Check before line-ending normalization. Investigate drift before reusing the case ID. The four author PDFs [C1](https://1stproof.org/assets/docs/batch2-C1sol.pdf), [C2](https://1stproof.org/assets/docs/batch2-C2sol.pdf), [C3](https://1stproof.org/assets/docs/batch2-C3sol.pdf) and [C4](https://1stproof.org/assets/docs/batch2-C4sol.pdf) matched the published [Week 1](https://1stproof.org/assets/docs/batch2-community-week1-hashes.txt) and [Week 2](https://1stproof.org/assets/docs/batch2-community-week2-hashes.txt) digests during planning. Only graders may consult them after candidate freeze. Alternative valid proofs earn full credit.

**Information conditions.** The pilot is closed-book, with no internet, persistent project memory or solution retrieval. Give models identical local tools and only whitelisted inputs. Provider requests pass through a separate broker. Mask problem numbers and author metadata where mathematically irrelevant. State that memorization is still possible. A second, separately scored research mode enables retrieval from a versioned pre-release corpus with provenance, query logs and exclusion of solution mirrors. Quarantine an exposed attempt and publish its reason in the local report. Human steering creates a separate assisted trial. Do not pool these conditions.

## Pilot and rotations

**Professor-first replay.** The [full campaign](protocols.md#seven-hour-public-campaign) counts a single submission per selected question. Report opening-only milestones separately from agent revisions. Use a single active contributor family per case. GLM 5.4 and the other active family review identical bytes. Record disagreements, dependency gaps, every missing worker and every ungraded case. Compare neither pathway as a randomized treatment. The [older joint design](runner-2026-12-25.md) included native synthesis and different assignment rules.

**Separate diagnostic, firstproof-workshop.** The [workshop procedure](protocols.md#first-proof-workshop) compares two author families on full Batch 3 Problems 5 and 8. Each gets the same initial prompts and an independent postdoc within its own panel. Later assignments depend on that panel's observations. Only the opening calls support direct matched comparisons. There is no baseline or repair arm. A separate audit or assisted research continuation gets a new run ID and stays outside the benchmark. Keep the solution files inaccessible to workers, including during any continuation. Version 7 used 16,384 tokens per call. Version 8 requests shorter manuscripts and reviews and gives them 24,576 tokens. The original pilot below keeps its version and budget.

**Current version 6.** Both councils use two blind reviewers. New plans require GLM 5.4. Historical GLM 5.3 receipts retain their original IDs. Keep the manifests separate. The standard cap is 36 calls and the compact cap is 24. Each quick quotient council uses three calls. The historical version 3 used one referee and caps of 28 and 20. Keep those results separate. Create a fresh plan before live dispatch.

Freeze a manifest before any calls. Include case and prompt digests, model catalog and effective reasoning settings, family map, tool and corpus versions, routing seed, arm order, context and output budgets, timeouts, concurrency, maximum attempts, human input policy and missing-data rules. Log availability failures separately. The historical direct-only comparison excludes the Professor. Only the authorized opening precedes the obstruction gate in new full campaigns.

| Arm | Design | Interpretation |
| --- | --- | --- |
| S | One direct generation per case per designated author. Use the [standard prompt](https://1stproof.org/assets/docs/openai-system-c-prompt.txt), injecting only the statement. Record any changes, including differences from the [Batch 3 web-enabled setting](https://1stproof.org/assets/docs/batch3-system-a-prompt.txt). | One-shot baseline for each author, with no downstream repair |
| F | DeepSeek supplies independent constructive and skeptical samples and writes the draft. Inkling and GLM review. | Value of a fixed workflow over S, with its extra cost visible |
| R | Inkling supplies the routes and draft, DeepSeek and GLM review. | Team comparison with two independently held review seats |
| B | On expansion, let the same author draft, self-critique and revise under the council's total generation and time caps. Use the same tools and final independent external grading. | Controls for spending more inference on the same task |
| P | Separately fork an eligible, frozen blocker to an ordinary extra attempt and to the fixed Professor under stated incremental caps. Keep the same subsequent review process. | Marginal verified progress among eligible blockers, with actual extra cost |
| U | Optional native Ultramath with explicit Platform scope and a fresh project. Log actual member models where observable. | System comparison only. Exclude from controlled role estimates. |

**First live pass.** Run S for the two author models and F and R on both cases, eight outputs in all. Alternate the order of F and R across cases and randomize S placement from a recorded seed. A compact council uses two independent route calls, one author call, two blind reviews and at most one repair followed by two new reviews. That gives at most eight calls per council and 36 generation calls for the pilot before any separate calibration. Never cut one of the two reviews to fit a repair. Score a partial or mark the attempt blocked. Use clean, isolated role contexts. Do not reuse a prior arm's answer.

**Historical comparison.** Version 1 used Kimi in the author rotation. Version 2 excluded Kimi from that rotation. The [200-assignment council](protocols.md#200-assignment-council) uses five matched pairs of 20-role panels with Kimi working on the hard lemma after each panel's isolated attempts. Keep these results separate from the earlier ten-focus council and the paired pilot score.

**Compact block.** The separate `--compact` variant omits the repair and its two rechecks. Each completed council gets two initial calls, one draft and two reviews, for a maximum of 24 attempts across the eight arms. An optional common effort must be supported by every participating model. Freeze it before dispatch. Report an exploratory change after a failed block separately from the initial protocol.

**Diagnostic subproblem.** `firstproof-quotient` is an explicitly narrowed version of Batch 3 Problem 5. It supplies a quotient definition and limits the target to that class. It keeps all three repeated terms, the parent digest and its own scope tag. It cannot enter the full-question score. The optional `--councils both` selects two complete panels for ten calls. `--councils F` or `--councils R` selects one for five. Omitting this option also includes the two one-shot baselines for a total cap of twelve. This diagnostic has no repairs. Keep the [separate reference argument](../examples/quotient/README.md) and its Lean and finite checks outside all panels.

**Expansion within the approved roster.** First run every selected worker on the same frozen tasks for each proposed role. Include correct and flawed controls in blind order. Hold other seats fixed and vary one eligible seat at a time. The `rotations` helper shuffles eligible IDs with a recorded seed, then cycles each role through each model exactly once per block. Repeat whole blocks with new seeds when affordable. Freeze a common upstream packet for component tests. In end-to-end runs allow downstream differences and label them accordingly. Never adapt assignments to interim mathematical scores.

Keep the screening set disjoint from evaluation. Compare matched cases, report raw differences and assistance rates, and cluster uncertainty estimates by problem when there are enough independent problems. Two pilot problems are a feasibility check. No winner or statistical significance claim follows from them.

## Grading

Use blinded mathematicians for the final evaluation. Shuffle anonymous manuscripts, hide provider and arm identities, obtain independent reports before discussion and retain unresolved differences. Operational agent referees are part of the tested system. Their votes cannot serve as ground truth. Without expert scores, report `awaiting_grading` and only mechanical results.

Use the [Batch 3 rubric](https://hexagonmath.org/pdf/2610.00244v1#page=11) in three separate columns.

| Axis | Scale |
| --- | --- |
| Correctness C | +1 sound throughout, +0.5 locally fixable errors, 0 explicit partial or blank, −0.5 substantial gaps, −1 untenable claim or no substantive progress presented as a solution |
| Exposition E | +1 clear, 0 readable with effort, −1 unintelligible |
| Attribution A | +1 adequately credited, 0 moderate omissions or reference errors, −1 serious invention or plagiarism |

Average available expert scores per problem, then weight problems equally. Report mean C, E and A, count with mean C ≥ 0.5, count unanimously correct, wrong full claims, abstentions, explicit partials, missing grades and failed dispatches. Distinguish a blank returned by a running system from a provider failure or an ungraded response. For a Batch 3-style aggregate count blanks as zero, including E and A, and show graded-only denominators alongside. Never silently remove failures.

Also record the following independently.

- **Understanding.** Have a second mathematician identify the key idea, reconstruct the hard step, explain a necessary hypothesis and assess whether a new question genuinely follows. Record each as absent, partial or clear, with an example. Keep this local measure outside First Proof scores.
- **Role performance.** Measure source entailment and locator accuracy, notation changes that alter meaning, precision and recall of seeded proof defects, false approvals, reproducible counterexamples, exact-target Lean checks and time to the first independently verified lemma.
- **Resources.** Keep per-role calls, retries, tool use, input, output, cached and reasoning usage, quota consumption if available, measured versus estimated spend, wall time, peak concurrency, human interventions and referee minutes. Report cost per accepted result only with a positive denominator. Do not infer a dollar price for unpriced quota.
- **Learning.** Track novel routes attempted, verified reductions, restored regressions, unresolved disagreements and the proportion of escalations that actually removed the blocker. Never reward length, consensus or raw lemma count alone.

The local report should contain the frozen manifest, anonymized artifacts, defect evidence, scores and denominators, a failure analysis and the next falsifiable question. Keep private traces separate from any later publication. [Community experiment guidance](https://1stproof.org/community-experiment.html) motivates the audit trail.
