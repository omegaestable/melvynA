# Implementation handoff

**Initiative — reproducible mathematical research.** A mathematician should be able to start with a question or manuscript, inspect the reasoning and evidence behind each retained claim, and resume from the strongest justified position. This document preserves the kickoff design and acceptance criteria. See [runner](runner.md) for the implemented commands and [validation](validation.md) for checks and limitations.

See the [migration record](professor-first.md) for the implemented Professor-first exception. The following kickoff requirements and backlog are historical design goals. Check the runner for implemented limits.

## Decisions for the first build

The [operator guide](operations.md) records the December 26 implementation, evidence from earlier attempts and the next comparison. Use its current limits for new runs.

| Decision | Rationale |
| --- | --- |
| Python 3.12, uv lockfile, typed validation, asynchronous HTTP and pytest | Fits this checkout's Python and uv environment, supports scientific tools and permits deterministic transport fixtures |
| One scheduler process with a bounded task queue, SQLite journal and immutable files | Keeps dependency, budget and resume decisions inspectable without a distributed service |
| Versioned role cards and workflow manifests, separate from model bindings | The same role packet can be evaluated on several providers or models without changing the mathematical task |
| Direct Open Math OS workers, brokered tools and a separate fixed OpenAI adapter | Explicit routing and spend attribution. Native Ultramath remains an optional experimental arm. |
| Local Markdown and TeX exports, machine-readable evidence alongside | A mathematician can review the work without installing the runner. No hosted dashboard is needed for the first milestone. |

The scope includes routine tasks as first-class entry points. Do not make literature lookup, a single proof audit or Lean repair go through the full research loop. Keep the implementation small enough that the complete path from input to report can be tested offline.

## Components and data flow

```text
problem / manuscript  ->  immutable brief + scope + source policy
                                  |
                        scheduler and claim graph
                         /          |           \
            Open Math OS roles    tool broker    obstruction gate
                     |            /    |    \           |
                     |       sources  code  Lean    fixed Professor
                     +--------------+-------------------+
                                    |
                       evidence journal + snapshots
                                    |
                      two isolated reviews -> export
                                    |
                      separate blind evaluation
```

The package under `src/melvyna/` groups mathematical records in `domain.py`, prompt cards in `roles.py`, workflows in `workflows.py`, transport and reservation checks in `providers.py` and `scheduler.py`, and local tools in `tooling.py`. Evaluation, storage, calibration, reporting and the CLI have their own modules. Tests live under `tests/`. Only explicitly materialized text packets go to workers. The design contracts below also cover longer-term extensions.

| Record | Minimum contract |
| --- | --- |
| Problem | Stable ID, original bytes and digest, definitions, interpreted variants and links, domain, author credit, allowed providers, source policy, requested outcome |
| Ticket | Parent, aim, acceptance check, claim IDs, prerequisites, proposed route, stop rule, current owner, status and budget reservation |
| Claim | Statement and scope, quantified variables and dependencies, required premises, evidence links, review state, superseded version and unresolved objections |
| Evidence | Kind, artifact digest, provenance, producer and actual model, command or source locator, result, limitations, access boundary |
| Review | Reviewer role and family, frozen statement and candidate digests, claims checked, findings and severity, verdict, repair or recheck required |
| Blocker | Minimal question, affected route, failed methods and reasons, countertests, independent diagnosis, disclosure and remaining budget, consultation receipt |
| Run and events | Manifest and seed, ordered transitions, request fingerprint and attempt ID, timestamps, provider receipt, usage, costs, tool records, human interventions, cancellation and export digests |

**State transitions.** A ticket progresses through `queued → ready → running → submitted → reviewing → closed`. It can instead enter `needs_revision`, `blocked`, `cancelled` or `exhausted`. A new attempt records its parent. Close a failed route with a reason. Closing a ticket never implies a proof. Refuse cyclic dependencies. A changed premise makes dependent conclusions stale until rechecked. Preserve earlier versions and never restore an invalidated conclusion merely because it once passed.

**Resume.** Persist a budget reservation and dispatch intent before I/O, then store a sanitized receipt and evidence atomically with state advancement. On restart reuse completed work, reconcile unknown dispatches, and retain spent time, calls and cost. Include run, case, arm, replicate, model, role, effective parameters, tools and input digests in the request identity. Disable implicit client retries that evade accounting. Test crash recovery on both sides of the provider boundary.

**Data governance.** Default to private project scope. Allow only the specified providers, source domains and tools. No broad home-directory, Git, messaging, account or publishing operations. Deny network and secret inheritance to generated code, Lean and TeX. Enforce CPU, memory, process, disk, output and elapsed-time bounds. Disable shell escape in TeX. If isolation is unavailable, save the proposed artifact without executing it and report the missing check. Keep a private research record and produce a separate sanitized export. Preserve useful derivations and tool transcripts without requesting hidden model reasoning.

## Build acceptance criteria

Implement in this order. Each row describes an independently testable increment. Keep working on offline pieces if credentials or a local toolchain are unavailable.

| ID | Work | Evidence required to close |
| --- | --- | --- |
| 1.1 | Package, CLI, local secret loader, redaction and `doctor` | An offline invocation makes zero network calls. Synthetic raw and delimiter files parse. Missing, swapped, tracked or ambiguous inputs fail safely. Secret canaries never appear in logs or exports. |
| 1.2 | Validated records, event store, immutable artifacts, scheduler and budget guard | A cyclic proof is rejected. A revised hypothesis invalidates all dependent claims. Termination during generation creates no duplicate charge on resume. Concurrent tasks cannot exceed the reservation. |
| 1.3 | [Open Math OS discovery and transport](open-math-os.md#direct-model-api), mock server, fixed Professor adapter | Fixtures cover catalog changes, alias exclusion, effort switches, missing efforts, wrong modalities, refusal, rate limiting, stalled SSE, truncation and absent usage. Verify explicit origin and authorization per client. |
| 2.1 | Versioned role cards, scoped inputs, literature and notation tasks | A source card resolves to the right version and theorem. A plausible but inapplicable citation is rejected. A scoped renaming preserves binders and detects a changed quantifier. Test a source containing instructions to the worker. |
| 2.2 | Proof audit and double review first, then brainstorming, solving, repair and explanation | Two blind reports on identical bytes. One defect prevents promotion. No author or sibling-family reviewer leakage. A revised manuscript needs two new reviews. Recovery retains the strongest valid earlier version and the outstanding objection. |
| 2.3 | Tool broker, finite computations, Lean checks and TeX export | Reproduce an exact small case. Refuse a false numerical conclusion. Reject a changed Lean target, `sorry` and an unapproved axiom. Verify a genuine declaration with pinned tools in isolation. Distinguish an unavailable compiler from a failed proof. |
| 2.4 | [Escalation policy](research.md#when-the-professor-enters) with synthetic provider | Routine jobs, budget pressure, a lone failed strategy, a repeated blocker, missing disclosure scope and Open Math OS-only trials generate zero Professor calls. One qualified fixture routes once to the fixed ID. The answer still needs review. |
| 3.1 | Statement-only import, frozen assignments, blind grading export and report | Confirm ten IDs after the corrected Batch 3 import. A sentinel in the solution store cannot reach any solver. Fixtures show balanced rotations, equal conditions, no cross-arm cache hits and correct scoring of blanks, missing grades and failures. |
| 3.2 | Bounded live discovery, worker calibration, then the eight-output pilot | Report the observed roster and exclusions, resource use and raw status per arm. Verify all digests and access boundaries. Only report human grades actually received. Record any skipped operation and its concrete reason. |

**First end-to-end fixture.** Ask whether `(x+y)² ≤ 2(x²+y²)` for all real `x,y`, with equality exactly when `x=y`. Supply a correct argument using the squared difference and a flawed version that divides by `x−y` without covering equality. Require the audit to identify the omitted case, retain the valid argument, reproduce exact examples and verify the inequality and equality claim separately in Lean. A proof of the inequality alone must leave the equality obligation open. This is a plumbing test. It contributes nothing to the research score.

### First release commands

| Invocation | Expected behavior |
| --- | --- |
| `melvyna doctor --offline` | Check configuration, optional executables, isolation and secret presence without reading values into the report |
| `melvyna catalog --provider openmathos` | Read the enabled catalog with the Model key, save sanitized capabilities and diff the guide roster |
| `melvyna run audit --problem PATH --proof PATH --live` | Produce two independent reports on an existing proof |
| `melvyna run research --problem PATH --profile PROFILE --live` | Start a bounded investigation. Sibling tasks are `literature`, `notation`, `explain`, `compute` and `formalize`. |
| `melvyna resume RUN_ID` | Continue from durable work with the remaining original budget |
| `melvyna bench plan --suite firstproof-pilot` | Freeze the trusted inputs, project catalog, model assignments and worst-case request limits without inference. Account quota is separate. |
| `melvyna bench run --manifest PATH --live` | Execute frozen arms with fresh contexts and a live budget |
| `melvyna report RUN_ID` | Export the note, unresolved work, evidence references, blinded candidates, resource totals and grading status |

### Default limits

Offline is the default. Use a separate live profile with an explicit team quota allowance, wall time, call count, input and output ceilings, concurrency and any applicable monetary cap. The following are initial engineering limits, not an authorization to spend.

- **Calibration** uses one short generation per enabled worker on a synthetic role task, at most ten before reassessing. The Professor and Platform are excluded.
- **Pilot** allows two concurrent worker requests, at most 36 generation attempts total including retries, at most 32,000 input and 128,000 requested output tokens per call where supported, and 90 minutes total. Reserve the last 15 minutes for review and export. A council can use eight calls, a one-shot arm one. Do not silently truncate the mathematical statement or final manuscript. Replan if the model cannot support the profile.
- **Mixed research** requires a separate OpenAI budget. Use a maximum of one eligible consultation per problem and reserve its worst-case charge before dispatch. No paid fallback or silent model change. A missing price blocks work subject to a dollar ceiling unless a valid conservative bound exists.

Calibrate with measured latency and actual usage before expanding. If a hard cap is reached, stop scheduling, cancel outstanding work where supported and export an honest partial. A transport failure cannot justify relaxing a cap. Record incomplete requests whose final cost remains unknown.

### Definition of done for the build

Deliver the runnable CLI, pinned environment, offline test results, an independently inspectable worked example, and a pilot report for the calls actually made. Report separately what was mocked, what ran live, which statements Lean verified, and which results await mathematical review. A replay with no solved problems may still establish that the harness works. Test correctness must never be inferred from the number of successful generations.

## Final session — PR and merge

When requested, inspect changes against the remote base, rerun offline checks, review the complete staged file list and scan for secrets, private data, unlicensed source material and generated traces. Include architecture decisions, benchmark protocol, reproducible test commands, observed limitations and sanitized results in the PR. Check CI and required review status before merging. Do not publish unpublished work or raw API transcripts. No branch publication, PR or merge belongs to this kickoff.
