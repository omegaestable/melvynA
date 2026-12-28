# How a research session works

**Design and current scope.** Give each problem a durable mathematical record. Each agent receives only the part of that record it needs. The [runner](runner.md) implements a bounded version of this workflow with two initial routes, one author, a fresh attempt at each unresolved step, up to two rewrites and two independent referees per complete version. This page also describes the broader research practice, including human checks and future extensions. The software cannot judge novelty or certify arbitrary proofs.

## Decide what to attack next

Let the first workers choose their arguments independently. When they agree, test the shared assumption most likely to fail. When they disagree, locate the first incompatible inference and compute it from the definitions. Record exactly what changed. Preserve a valid lemma even when a more ambitious claim fails. Do not spend another author turn on an unavailable vote.

For ordinary work use [one focused solve](runner.md#solve-a-question). If a difficult implication survives two distinct failed attempts, freeze the failure calculations and a countertest for [one consultation](runner.md#exceptional-consultation). The Professor first tries the step and can propose one useful test. Reuse a prior task if the acceptance criterion is unchanged. A later correction or objection needs a fresh derivation. The [audit](harness-audit.md) gives examples where reviewers caught real mistakes, missed a shared premise or objected incorrectly.

## Choose the smallest useful workflow

| Request | Work performed | Deliverable |
| --- | --- | --- |
| Find related work | Librarian searches, source checker reads originals | Annotated bibliography, precise comparisons, unresolved leads |
| Standardize notation | Notation editor builds a reversible dictionary, second reader checks meanings | Annotated rewrite, symbol table, ambiguities and semantic diff |
| Understand a paper | Expositor reconstructs the argument, skeptic tests assumptions | Proof map, worked example, central mechanism, failure cases, new question |
| Check a proof | Two isolated referees inspect the submitted version, then reconcile findings | Two reports, defect list with locations, strongest valid subclaim |
| Compute | Experimentalist specifies the experiment, programmer runs it, checker reproduces it | Reproducible script, data, bounds or explicit witness, limitations |
| Formalize | Translator states the target, independent reader audits it, prover iterates with Lean | Source, exact target, environment, checker transcript, remaining holes |
| Attack an open problem | Full workflow below, escalating only a hard mathematical block | Full proof or disproof candidate, or an explicit unsolved outcome with private evidence |

Direct tasks stop at their deliverable. The user can request a combination. A tool or citation failure goes back to the responsible role. It cannot trigger an OpenAI call.

## Adapt BMAD to mathematics

Use [BMAD's four activities](https://docs.bmad-method.org/start/how-bmad-works/), its [ticket hierarchy](https://docs.bmad-method.org/reference/ticket-tree/) and [multi-agent discussions](https://docs.bmad-method.org/customize/run-multi-agent-discussions/). Here an initiative is a research question, an epic is a strategy or substantial reduction, and a story is a checkable obligation. A spike investigates feasibility. The ticket carries the specification, decisions and evidence. Mathematical dependencies can cross branches, so record them in a directed acyclic graph in addition to the ownership tree.

| Activity | Research adaptation | Condition for leaving it |
| --- | --- | --- |
| Clarify | Analyst records the verbatim statement, definitions, quantifiers, intended equivalence, conventions, permitted sources and privacy | The original and any interpretation are distinguishable. Ambiguities have explicit cases or await a decision. |
| Plan | Research lead identifies what would prove or refute the target, decomposes it and budgets alternatives | Each route has an initial test, failure criterion and next obligation. |
| Build and verify | Specialists produce arguments, references, witnesses and proof files. Referees review independently. | Each retained claim has support or a named gap. The target has an explicit disposition. |
| Learn and adjust | Expositor explains the mechanism. Archivist records failures, decisions, credit and next questions. | A new session can continue from a cited checkpoint. Only reviewed material enters reusable knowledge. |

This adapts the method in a local runner. BMAD installation, persona simulation and automatic commits are unnecessary. Each independent seat gets a distinct provider call and isolated context. The human mathematician owns the question, interpretation and decision to claim a result.

## Council procedure

1. **Freeze the brief.** Preserve the original TeX and hash, even when it contains broken macros. Record each repair. Give variables domains, binders, dependencies and units. For each reformulation, prove both implications or mark the direction available. A changed hypothesis creates a separate claim.
2. **Establish the boundary of known results.** The librarian searches original terminology, translations, equivalent statements and nearby lemmas. Fetch primary sources, record failed searches, compare hypotheses and check versions. An unseen reference is a lead. With retrieval disabled, plausible recollections remain explicitly unverified.
3. **Explore independently.** Begin with a constructive or structural approach, an alternative reduction and a skeptic looking for counterexamples. Each registers its object, key idea, first distinguishing test and kill criterion before seeing peer work. The lead compares overlap by method and bottleneck. Merge duplicates and preserve dissent. Revisit a failed route only with a recorded new ingredient.
4. **Share evidence.** After the initial round, post compact results with claim IDs, dependencies, evidence and missing steps. Keep scratch work private to each branch. Prioritize obligations that unlock several routes or quickly falsify an assumption. A solver develops the strongest surviving route. A separate author makes the argument self-contained and identifies its hardest inference.
5. **Stress-test the crux.** Attempt the smallest nontrivial case, limiting cases and a counterexample to any strengthened assertion. Check quantifier order, uniformity, dependence of constants, regularity, compactness, choice of representatives, convergence and boundary cases as applicable. Send tractable subclaims to computation or Lean. A disproof must verify every hypothesis and failure of the actual conclusion.
6. **Review, then repair.** Freeze a candidate and run the two reviews below. Route localized objections to the relevant specialist. Preserve every version. On a repeated unchanged gap, try a materially different route, assess Professor eligibility or stop. Reserve enough budget for both reviews and export before launching another round.
7. **Explain and close.** State precisely what is established, what remains conjectural and which hypotheses matter. Give a small example, why the key step works, what breaks without a hypothesis, and a follow-up question with a discriminating test. Include an annotated dependency graph, negative results, contributions and a reproducible evidence index. A partial result can be the final output.

### What each specialist owes the next

| Role | Required output | Reason to return the work |
| --- | --- | --- |
| Analyst and notation editor | Immutable source, scoped symbol map, before/after statements, unresolved type or binder conflicts | A global replacement conflates meanings, loses a quantifier or changes a definition |
| Librarian and independent source checker | Author, work, stable URL, version, theorem/section/page, exact claim used, hypothesis-by-hypothesis application, idea credit | Reference exists but does not imply the step, version conflict or inaccessible text |
| Research lead and strategist | Competing routes, explicit dependencies, test for each route and priority rationale | Two versions of the same idea, circular reasoning or unstated equivalence |
| Solver and proof author | Lemmas, complete derivations, exact uses of inputs, open obligations | A hard step is called standard or an auxiliary result is mistaken for the target |
| Skeptic and experimentalist | Attempted falsifications, witnesses and independent checks, range of validity | A failed search is presented as a universal theorem |
| Referee A, reconstruction | Rebuild each inference with definitions and cited lemmas. Supply missing derivations or identify the first failure. | A verdict without a checkable account of the crux |
| Referee B, adversarial | Try to break the conclusion, cases, dependencies, citations and interpretation. Specify what would resolve each objection. | Agreement based on plausibility or exposure to the other verdict |
| Lean translator, prover and checker | Target correspondence, tactic or term proof, clean verification with audit record | Statement drift, unapproved axioms or a successful build of an unrelated target |
| Expositor and archivist | Short mechanism, readable manuscript, source and contribution index, strongest partial result, next step | Polishing changes mathematical content or conceals a gap |

The **scheduler** handles permissions, state, accounting and routing in code. The lead proposes priorities. The **Professor** can open an authorized full campaign case or advise on a qualifying mathematical obstruction. Neither the lead nor the Professor can approve a proof.

## Double verification and version control

Send A and B the same statement, manuscript, dependencies and permitted source bundle. Hide the author, model IDs, confidence, prior decisions, other referee's work and any Professor attribution. They run in separate sessions with fresh memory. Use distinct model families for A, B and the author. If independence is unavailable, label the review incomplete. Distinct families reduce correlated error but do not guarantee independence.

Each report names the candidate digest, the obligation IDs checked, the hardest step rederived, verdict (`pass`, `gap`, `invalid` or `uncertain`), and findings with location, severity, mathematical reason and a proposed test. A missing report, unresolved objection or disputed source blocks promotion. Preserve both reports before any discussion. A third specialist may examine the disputed step. A majority vote cannot close it.

For a repair, link changes to finding IDs. A rewrite that regresses can be abandoned in favor of a preserved candidate. A genuine objection against that earlier proof follows it back. Invalidate dependents transitively when a premise changes. Recheck the exact final manuscript and dependencies with two fresh readers after any edit, including editing for length. Bound repair rounds and retain the best still-valid checkpoint on timeout.

Keep **support**, **review** and **scope** separate. For example, a finite computation can be reproduced twice and still support only a conjecture about all sizes.

| Dimension | Values and decision rule |
| --- | --- |
| Support | `conjecture`, `heuristic`, `computed`, `cited`, `argument`, `lean_checked`. Attach multiple evidence records where applicable. |
| Review | `pending`, `disputed`, `refuted`, `double_reviewed`, `human_accepted`. Only humans record human acceptance. A refuted proof need not refute its conclusion. |
| Scope | Exact target, direction, lemma, restricted case or experiment. A proof of a different statement cannot discharge the target. |
| Run outcome | `candidate_proof`, `candidate_disproof`, `partial`, `open` or `blocked`. Full candidates require the exact target, closed dependencies and both reviews. Record mechanical verification separately. |

An argument can be publishable only after scholarly review, even when a formal statement has passed Lean. A blocked tool run and a mathematically open question carry different information.

## When the Professor enters

The [full First Proof preset](protocols.md#seven-hour-public-campaign) has one separately authorized initial attempt per selected problem. It receives the exact frozen question and solving instructions alone. Challenge any proposed route and subject the candidate to the same blind gate. The opening cannot qualify a consultation. Apply the following blocker rules to every later call and to standalone research.

The gate combines operator-supplied mathematical evidence with deterministic checks on disclosure, scope, budget, time and prior dispatches. The operator must verify the substance of the following conditions.

- The task is a hard research problem. The blocker is a precise lemma or conjecture necessary to advance the selected route, with no remaining routine dependency.
- At least two substantively different attempts have failed at a documented obstruction. A skeptic has tried to refute it, and a fresh independent specialist confirms the mathematical gap. Search, example checks and formal tests are recorded where applicable, with reasons for omissions.
- No cheaper unblocked route is ready. The same obstruction has no prior consultation, the run permits OpenAI disclosure, and the time and spend reserve covers the call and follow-up reviews.

Send the minimal self-contained statement, definitions, established inputs with evidence, two failed attempts, exact failure locations and **one** question. Ask for a derivation, counterexample, weaker sufficient lemma or precise explanation of the missing ingredient. Default to one consultation per problem, zero in routine work and Open Math OS-only benchmarks. Never use the Professor for triage, programming, citation lookup, notation, grading, tool repair or tie-breaking. If unavailable, preserve the blocker. Do not substitute another model.

An explicitly authorized investigation may reserve up to four Professor rounds for the same obstruction. The default ceiling is 128,000 tokens including reasoning. Two fresh author-family workers reconstruct and challenge each assignment. An optional [Sol exchange](protocols.md#connected-research) develops their results before Kimi rechecks the obstruction. Require a fresh Kimi `BLOCKED` diagnosis, an assessment of each task ID and a narrower question before proceeding. Exhaustion triggers worker development even without visible advice. Transport uncertainty stops paid dispatches. GLM and the other author family remain available for blind review.

For a single [feedback-only consultation](protocols.md#continue-a-frozen-panel), ask the Professor to preserve useful derivations, locate failed steps and delegate the actual solution. This mode requires the structured feedback and forbids a second Professor wave. A completed consultation still leaves every mathematical claim subject to verification.

The response becomes an unverified proposal. A worker reconstructs it, the skeptic attacks it, and the standard checks apply. Record whether the obstruction was actually removed and at what incremental cost. See [provider settings](open-math-os.md#fixed-professor).

## Computation and formalization

**Computation.** Specify the mathematical quantity, admissible inputs, expected invariant, error model and stopping rule before generating code. Run in an isolated workspace without credentials or network access. Record source, dependency versions, command, seed, precision, resource caps and raw outputs. Cross-check a small instance by a second implementation or exact arithmetic. Distinguish Monte Carlo evidence, exhaustive finite coverage and certified bounds. A floating-point anomaly needs an exact witness or a rigorous error certificate. A universal conclusion from finite enumeration needs a proved reduction and coverage check.

**Lean.** Translate definitions and quantifiers before proving anything. Have a different reader compare the formal statement to the source, including implicit instances, nonemptiness and nonvacuity. Freeze the target and permitted imports separately. Pin Lean, mathlib, toolchain and dependency revisions. Give each prover branch only a proof body or a separately reviewed auxiliary file. Use bounded diagnostic feedback, a clean rebuild, a trusted statement comparison and a transitive axiom audit. Reject placeholders, changed definitions, extra assumptions and axioms outside the audited allowlist (initially `propext`, `Classical.choice`, `Quot.sound`). Treat native evaluation axioms as a separate trust decision. For untrusted output use [Lean's validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) and [comparator](https://github.com/leanprover/comparator) with a trusted reference. Record any unavailable verification stage. Only the exact checked declaration earns the formal label. A checked lemma leaves the larger conjecture open.

## Example of a useful failed attempt

Suppose a target requires one witness working for every parameter. A solver constructs a witness separately for each parameter. The ledger keeps the latter result as a weaker lemma and opens the missing uniformity step. The skeptic tests the relation `R(w,p) ≡ (w = p)` on two points. This refutes the proposed logical shortcut, leaving the original mathematical claim undecided. Both the example and the precise obstruction survive a restart. Merely changing the order of the quantifiers in the manuscript cannot resolve it.
