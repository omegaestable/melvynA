# Erdős 200 campaign refactor plan

**Prepared 26 December 2026 from the paused campaign** `6e01d677534e418c`.

## Current disposition

The campaign is paused with 11 run journals, no full candidate, 18 queued assignments, 17 marked open and one marked review required. The last journal remains unfinished, with an unknown call and one unknown blind-review outcome. Several calls that were pending when the pause was requested have since returned in the journal, although the paused campaign task snapshot has not changed. Preserve the journals as historical evidence. Do not resume this campaign as the vehicle for the refactor.

The campaign did useful exploratory work, but its task ledger and stage gates do not make mathematical progress easy to distinguish from completed work. The next effort should first repair the handoff and evidence lifecycle, then run a short, bounded proof audit against the strongest existing candidate.

## Mathematical record to carry forward

Keep the exact target fixed. For $L(N)$, the maximum length of a prime arithmetic progression with positive difference and final term at most $N$, determine whether $L(N)=o(\log N)$.

The strongest established elementary bound in the record is
\[
L(N)\le (1+o(1))\log N.
\]
It follows because a progression of length $k$ must start at $a\ge k$, and every prime $p<k$ must divide its common difference. This is not the desired little-o conclusion.

Carry the following claims with their exact scopes and evidence labels.

1. **Astra opening, unverified.** The Professor proposed a multiscale interval sieve with exceptional fraction at most
   \[
   \exp\left[-\left(\frac{1}{8\log 2}-o(1)\right)\frac{k(\log\log k)^2}{\log k}\right]
   \]
   for the stated $B=1$ endpoint and slab settings. It also proposed an approximation to the integer survivor count within 0.005. Its decisive signed estimate on actual positive multipliers remains unproved. No two independent reviewers have audited the complete multiscale derivation.
2. **Finite slab certificates.** The $k=13$ two-bin exclusions were repaired after correcting $X=12Q$, and the candidate lifts have explicit composite-term witnesses. Local scans at $k=13,15,17$ found no survivors in their respective tested ranges. These finite checks have no asymptotic force. The later $k=17,\theta=3/4,B=1$ council produced a divisor cutoff and received one PASS and one GAP review for a scoped reduction. It did not run the exhaustive interval scan.
3. **Late-band averaging obstruction.** Convex averages of hit-independent filters that all approximate the same survivor indicator within 0.01 preserve that approximation. The zero-hit Boolean assignment defeats an exclusion argument based on that approximation and the hit budget alone. This obstruction does not rule out a signed estimate using actual congruences. A scoped lemma received two passes.
4. **Reciprocal divisor sum.** Sol derived $0\le J(M)\le\log 2+o(1)$ on the stated $B=1$ slice, while the zero mode grows like $e^{-\gamma}k^2/(4\log k)$. This rules out a fixed relative floor against that zero mode. Sol also proposed concentration for most endpoints. The sparse endpoints passing the early sieve remain uncontrolled.
5. **Positive phase and finite reductions.** The phase identity is exactly $F(0)-F(1)$. Finite $k=6$ and $k=7$ all-prime examples rule out an unqualified all-$k$ phase lower bound, not eventual exclusion. The $k=17,\theta=3/4,B=1$ work reduces the finite question to divisors through 4007 and received one PASS and one GAP review for that reduction. It is not an exhaustive scan.
6. **Professor follow-up.** The latest Astra consultation in the Sol exchange reports a sharp (k=15) least-hit value 79, an actual-endpoint count avoiding selected early tests, an all-(B) approximation with conductor cutoffs, and a narrower signed frequency sum. Astra leaves that signed bound, the restricted eventual implication, and Erdős 200 open. The endpoint estimate and exceptional-character handling need independent audit.
7. **CRT task.** The `k2-counter` council found a quantitative obstruction to extending finite prescribed-test arguments and no unbounded all-prime family. One Kimi synthesis returned a scoped extension, while the other Kimi synthesis and an Inkling review remained unknown or pending. The council did not close the task.
8. **Last in-flight weighted-transfer council.** The two Kimi seeds disagreed about the low-$s$ deletion. One says the high-support deletion is valid conditional on the Chebyshev-filter bounds. The other identifies the low-$s$ case, including $B=1$, as unproved. Their postdoc replies still disagree. Inkling returned a GAP review on the claimed lower conductor bound, and the second review has unknown status. This is an unresolved proof obligation, not a completed audit.

All provider-derived statements above remain claims at their recorded scope. A scoped PASS is not a verdict on Erdős 200. No Erdős 200 Lean or TeX verification was performed.

## What failed operationally

### Task accounting and closure

Tasks are registered from parsed Kimi consultation tasks in `threads.register`. Each new task starts open. `threads.assign` chooses the task with the fewest council attempts plus prior visits, so a stream of consultations expands the queue while only one task is attached to each new council.

`threads.account` records a council attempt but does not close the task from its evidence. An exchange must provide exact `TASK <id>: OPEN|REFUTED|RESOLVED ...` coverage. A non-open disposition becomes `review required`. The code then closes it only when the parent council also has a qualifying standalone-passing full candidate containing the task ID. A reviewed standalone lemma is recorded under `local_reviews`, but that record does not participate in closure. This is a poor fit for useful, properly reviewed intermediate results and leaves `review required` items stranded.

The ledger therefore conflates at least four conditions: not attempted, attempted without usable evidence, evidence awaiting review, and reviewed but not sufficient for the task. It also labels an assignment “resolved” in the same mechanism that should distinguish mathematical task disposition from theorem truth.

### Research and handoff

- The opening packet retained only an excerpt of Astra’s long manuscript. The first DeepSeek analysts consequently spent substantial output reconstructing the one-scale barrier, while the terminal-scale multiscale argument was the part requiring audit.
- Several rounds returned partial drafts. Reviewers sometimes passed a scoped lemma even when the draft’s other claim weakened an already established bound. The interface must keep each claim’s scope and provenance visible through revision.
- A rewrite changed the unconditional leading coefficient from 1 to 2 and introduced a false-looking open case (a\le k), although (a\ge k) follows immediately from the progression itself. The weak result passed review as stated. Draft comparison against the strongest prior result was missing.
- Full handoffs exceeded input limits. One exchange ended because the complete required derivation did not fit. Context selection needs a mandatory compact derivation and an explicit omitted-material record, not silent excerpting of the decisive argument.
- Finite scans and repeated local variants consumed cycles while key asymptotic obligations remained unassigned or unevaluated. The workflow did not set a stopping rule for finite evidence whose mathematical scope was already settled.
- There were HTTP 502 and 524 errors, unknown outcomes, and an incomplete reply. The journal preserves these states, but the task dashboard does not foreground how they prevent downstream work.
- The live campaign used no Ultramath. Project token totals were known for returned calls, but project-level charges were not. Team-wide Platform usage cannot be attributed to this campaign.

## Refactor objectives

1. Make the mathematical frontier and exact missing implication visible before displaying activity totals.
2. Separate task status, evidence status, review status, and theorem status.
3. Ensure every task receives an explicit disposition and a next action, even if it remains open.
4. Bound task creation and require evidence that a new task is distinct and decision-relevant.
5. Preserve decisive derivations across handoffs under byte limits.
6. Prevent revisions from silently weakening the strongest established theorem.
7. Reduce paid calls until an independent audit validates the selected proof route.

## Staged plan

### Stage 0: Freeze and index the paused evidence

- Keep the current campaign and run journals immutable as the historical baseline.
- Export a private index of the 11 runs, manifests, call receipts, errors, exact candidate digests, reviews, and current task state.
- Mark the last in-flight council and each pending or unknown dispatch as requiring receipt reconciliation. Do not replay uncertain paid calls automatically.
- Add no new mathematical tasks during this stage.

**Exit condition:** every run has a concise outcome, every pending/unknown/incomplete call is visible, and no claim is attributed to a reviewer who did not see the same bytes.

### Stage 1: Repair the evidence and task state model

Replace the single task `status` with orthogonal fields. Keep backward-compatible reads for existing journals.

- `work_state`: `queued`, `assigned`, `attempted`, `blocked`, `complete`.
- `evidence_state`: `none`, `partial`, `candidate`, `counterexample`, `computation`.
- `review_state`: `not_requested`, `pending`, `passed`, `failed`, `not_required`.
- `mathematical_disposition`: `open`, `resolved_for_scope`, `refuted_for_scope`, `stale`, `duplicate`.
- Store a one-line bounded reason, exact scope, source claim ID, producing journal and call slots, digest of the reviewed artifact, reviewer families, and next test.

Never make a standalone lemma pass silently close a larger parent. Allow it to close only the matching scoped task, after the task’s stated acceptance test is met. Full target status remains independent.

**Required checks:** migration fixtures for old campaign JSON; transitions for partial, blocked, reviewed lemma, full candidate, refutation, stale task, duplicate, and interrupted exchange; all transitions retain provenance and scope.

### Stage 2: Change assignment selection and task creation

- Do not add tasks directly to the active queue from every consultation. First deduplicate against open tasks using stable source IDs and explicit statement comparison.
- Require each proposed task to name the exact parent gap, the implication it would establish, the acceptance evidence, whether success is necessary or merely sufficient, and why existing tasks do not cover it.
- Cap the active queue. Place other proposals in a backlog pending triage.
- Prioritize by dependency position and expected discriminating value, with transport failures and missing work kept distinct from mathematical blockage. Do not use model vote count or novelty score as proof strength.
- Give each task a bounded number of independent attempts. After that, require a revised task statement or a concrete test before another call.
- At the end of every council, require dispositions for the assigned task and any inherited task it explicitly addresses. Missing coverage becomes an operational error, not an implicit success or silent open item.

**Required checks:** no duplicate task growth on resume; only one active priority task per pair; tie-breaking deterministic; backlog does not starve older obligations; unknown call outcomes do not count as mathematical attempts.

### Stage 3: Build a durable proof packet and preserve theorem strength

Create a compact, versioned proof packet containing only:

1. exact target and hypotheses;
2. strongest established theorem with source and scope;
3. one selected candidate argument, including all definitions and dependencies;
4. exact open implication;
5. prior objections and their dispositions;
6. one falsifiable test and its interpretation.

Keep the complete source manuscript in the host record. When a worker packet must be shortened, use a structured condensation reviewed against the source and include source digests plus an omission list. Never reduce the decisive derivation to an excerpt or send the raw private run log.

Add a theorem-strength comparison before accepting a revision. Flag any conclusion weaker than a previously established bound, any changed quantifier, newly opened case, stronger hidden hypothesis, or lost dependency. Require explicit explanation before replacement.

**Required checks:** byte-budget test with full relevant derivation; reconstruction test that checks every equation and hypothesis in the compact packet; regression fixture for the (a\ge k) argument and coefficient-1 bound; digest equality for blind reviews.

### Stage 4: Run a narrow offline mathematical audit

Before any fresh paid calls, prepare two independent audit packets from the existing work:

- **Packet A:** Astra’s complete §§4.2–4.4 multiscale argument, its rank-vector sum, interval kernel estimate, constants, and precise applicability to the B=1 endpoint statement.
- **Packet B:** the latest positive-endpoint density and exceptional-character argument from the Astra follow-up, with all auxiliary sets, uniformity claims, and the proposed signed (S_{hi}) obligation.

For each packet, list every lemma as `proved in packet`, `cited theorem`, `computation`, or `open`. Ask an independent mathematical audit to find the first invalid line, not to rate the answer. Recompute numerical constants locally. Keep the verdict on a lemma separate from the target result.

**Exit condition:** one route has a coherent dependency chain and no unresolved correctness objection inside its claimed scope, or both routes are explicitly blocked at a precise lemma. No live campaign until that exit condition is met.

### Stage 5: Small, controlled live validation

If the offline audit leaves one promising route, use one bounded pair on its single decisive obligation. Follow the repository’s provider rules: DeepSeek and Inkling as matched authors on frozen inputs, Kimi only on the resulting hard mathematical obstruction, and GLM plus the other family for a complete candidate’s blind review. Astra remains fixed and can be used only under the existing Professor-first authorization and blocker rules.

Do not enable Ultramath as a substitute for the direct proof audit. Any native trial is a separate authorized experiment with its own project and metering.

**Exit condition:** two independent reviews on identical candidate bytes, a checked exact scope, reconciled paid receipts, and no unresolved errors that affect the conclusion. A pass on an intermediate lemma does not promote Erdős 200.

## Dashboard and reporting changes

Put these fields at the top of the campaign report:

- exact target and current theorem status;
- strongest supported claim and its scope;
- first unresolved implication;
- active priority task and owner;
- task funnel counts by work, evidence, review, and disposition state;
- calls that failed, returned no visible answer, are pending, or have unknown billing;
- latest complete candidate digest and its reviewers, if one exists.

Report completed calls and provider-reported tokens separately from unknown outcomes. Show local cost estimates, reservations, provider-confirmed charges, and team-wide usage in separate rows. A single `outstanding` task total should not be the main progress indicator.

## Implementation order

1. Add a typed task-state representation and backward-compatible state loader.
2. Refactor task transitions into a small explicit transition function.
3. Update assignment, account, and dashboard paths to consume the typed state.
4. Add migration and lifecycle regression tests.
5. Add proof-packet packing and theorem-strength regression checks.
6. Rebuild the paused campaign report without changing source journals.
7. Run offline validation and the paired olympiad control.
8. Perform the narrow offline math audit, then decide whether a new small live pair is justified.

Do not mix this refactor with a new mathematical campaign launch. Keep the campaign data private and use new run IDs for any later authorized inference.

## Concrete next test

Construct a synthetic lifecycle from the paused `late-band-whole-correlation` task:

1. council produces a reviewed standalone lemma that exactly meets the task’s acceptance test;
2. the whole Erdős 200 candidate remains partial;
3. the task becomes `resolved_for_scope` with the lemma digest and both reviewer identities;
4. the root theorem stays unresolved;
5. the dashboard reports one resolved scoped task and zero full candidates.

This tests the central repair: mathematical work can close the task it answers without falsely closing the parent theorem.
