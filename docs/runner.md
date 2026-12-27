# Running melvynA

Use the [quick start](../README.md) from the repository root. All examples below assume the virtual environment is active. Alternatively prefix each command with `uv run --locked`. The CLI writes UTF-8 artifacts to `.melvyn/`. They include the supplied text, drafts and worker replies. Treat this directory as private research data.

## Solve a question

`melvyna solve question.md` discovers the catalog and previews the question hash, seats and limits. Append `--live` to send the question to project models. The default uses DeepSeek at high effort. Use `--author inkling` to swap the writing and reconstructing families. GLM 5.4 independently tries to refute the manuscript. A qualified `--blocker gap.json` enables a Kimi attempt. This entry point has no OpenAI dispatch.

Two independent calls within the author family try construction and falsification. A single author must join the strongest arguments into a complete answer. Incomplete work goes directly to a fresh attempt on the missing step. Objections to a full draft go to the same repair process. Up to two fresh attempts and rewrites are available. Each complete revision requires two new independent reports on identical bytes. A repeated unchanged draft stops the cycle. The maximum is 13 project calls, or 14 with Kimi. Time and context limits may stop work earlier.

Open `.melvyn/runs/ID/report/index.md`. A candidate links to the exact reviewed body. Unsolved attempts remain in the private evidence journal. Use the [control pair](../examples/olympiad/README.md) before increasing the budget.

For a harder question preview `melvyna solve question.md --team`. This adds up to eight calls and permits four in flight. Three independent approaches join the two initial routes. Two specialists test compatibility and try to break the common premise. A synthesizer checks the implication chain. One cleaner and a separate comparison can act on the first complete article before review. An ambiguous comparison restores the baseline. A gap in the baseline returns to research. Both reviewers see only the exact question and selected version. The maximum is 21 calls, or 22 with a qualified Kimi blocker. See the [operator guide](operations.md) for using a completed native lead.

## Choose the shortest path

| Command | Work and maximum requests |
| --- | --- |
| `doctor --offline`, `demo`, `report ID`, `usage` | Local only. The demo uses four scripted reports. The usage command aggregates live receipts across this checkout, including failures and unfinished calls. It cannot read a team balance. |
| `catalog` | Project Model API discovery. Saves capabilities to `.melvyn/catalog.json`. No generation. |
| `calibrate --live` | One synthetic counterexample check each for DeepSeek and Inkling. |
| `run audit` | Two blind referees read the same proof. No repair or tie-break. |
| `run literature`, `notation`, `compute`, `explain` | One specialist and one separate checker. The outcome is a proposal. |
| `run formalize` | Two requests. With a trusted header, allow one extra proof-body revision on a failed diagnostic. |
| `run research --quick` | One focused draft and two blind reviews. Three calls maximum before optional retries. No Professor, repair, search or separate exposition. |
| `run research` | Plain research uses the solve loop with an additional explanation on success, up to 14 calls. Explicit consultation and workshop protocols have separate budgets. Add one for literature when sources or a query are supplied, one for a hard blocker with Kimi, up to four per authorized Professor wave and any explicit HTTP retry allowance. |

Commands under `run` require `--problem FILE --live`. Use small UTF-8 inputs and repeat `--source FILE` for exact supporting material. The CLI sends those texts to the selected project models. Check permission to disclose them first. Do not include identifying information in a manuscript intended for blind review. Anonymization removes routing metadata. It cannot recognize every self-identification in prose.

For `run research`, Inkling is the default author. Select `--author deepseek` to rotate the writing role. The other family reconstructs the proof and GLM 5.4 tries to refute it. A standalone audit defaults to DeepSeek and Inkling. Declare prior contributors with `--author-family` using each provider ID prefix. The planner excludes those families before any generation. Repeat `--referee` to request eligible reviewers. The planner always requires two independent families and reserves GLM for blind review. The older `three-family` option is a compatibility alias. Use `report` for historical runs.

The extended `run` commands use low reasoning effort when supported by the assigned workers. Select `--effort provider` for provider defaults, or a supported common level such as `--effort high` for a specific investigation. The Professor always uses maximum effort. For a fast, focused lemma, try the first command below.

```sh
melvyna run research --quick --problem lemma.md --profile three-family --live
melvyna run audit --problem question.md --proof argument.md --author-family moonshotai --profile three-family --live
melvyna run research --problem question.md --source definitions.md --author inkling --live
melvyna run explain --problem question.md --source argument.md --live
melvyna run notation --problem question.md --live
melvyna run compute --problem experiment.md --live
melvyna run formalize --problem examples/squares/problem.md --header examples/squares/Bound.lean.in --live
```

## 200-assignment council

For **200 student assignments** on the full hyperfield question, use the larger profile below. Check the team quota first. The planning command discovers the enabled models without generating text. Add `--live` once to launch.

```sh
melvyna platform --usage
melvyna council --hyperfield --students-200
melvyna council --hyperfield --students-200 --live
melvyna status RUN
```

The ceiling is **230 calls**. Each of ten panels has 19 specialist students, one student author, one Kimi postdoc and two blind reviews. Inkling and DeepSeek each have 100 student assignments and five reviews. GLM reviews ten manuscripts. Five matched pairs explore repeated inputs, explicit witnesses, small tables, maps and lifting, and intersection criteria. Each panel runs an independent student check alongside Kimi, then two students separately develop and attack the postdoc's proposals. Both council sizes now finish a matched pair before starting the next. Opening attempts stay independent. Subsequent seats share findings within each author family. There is no OpenAI allowance.

`platform --usage` uses the separate Platform key to resolve the selected team and project and read the team's aggregate five-hour and weekly windows. It does not measure project-specific charges. `usage` remains local and uses no key.

Run `melvyna bench fetch` once, then `melvyna council` to inspect the catalog and budget. `melvyna council --live` starts a new run with at most 200 model requests. Use `melvyna resume ID --live` after interruption. Avoid relaunching a fresh run to inspect progress. Run `melvyna report ID` to rebuild the local panel overview and linked assignment notes.

Use `melvyna council --hyperfield` for a single-problem plan with five matched pairs on Batch 3 Problem 5. Add `--live` only to start a new run. The five focuses cover direct argument, normalization, finite counterexamples, compatible witnesses and structural reduction. Keep this separate from the default two-problem profile.

Use `melvyna council --erdos-200` to plan five matched pairs on [Erdos Problem 200](https://www.erdosproblems.com/200). This profile needs no First Proof downloads. Only `--live` starts generation and the public metadata search. The five focuses are exact divisibility, uniform sieve bounds, constructions, residue coverings and exceptional pairs. The host saves a single arXiv lookup for all panels. Only the literature seats receive the raw leads. Metadata cannot certify a claim. First Proof profiles remain closed-book.

Use `melvyna council --erdos-200 --from-professor RUN` to plan the next round from a qualified consultation. Add `--live` to launch it. The host checks the receipt and model identity and extracts only the bounded summary and assignments. It keeps the exact question fixed. Five pairs test derivation, error terms, boundary examples, reductions and synthesis. Later specialists use different constructive and adversarial instructions. Referees see only the question and draft. The follow-up cannot call the Professor.

The default pairs tackle three graph questions and two hyperfield questions. Each pair uses the same question and focus, with DeepSeek and Inkling as opposing authors. Their order alternates by focus. The first two roles start independently on matched inputs. Only these ten initial pairs support matched comparison. Later stages receive bounded notes from earlier stages and a handoff from the same author family on the same question.

| Stage | Roles and handoff |
| --- | --- |
| 1 | Analyst and strategist propose a reduction and a construction independently. |
| 2 | Skeptic and experimentalist stress-test those proposals. |
| 3 | Literature specialist checks supplied leads and the boundary-case specialist tests endpoints. |
| 4 | Constructor and obstruction specialist test a family against necessary conditions. |
| 5 | Lemma prover and hypothesis auditor justify the strongest local claim. |
| 6 | Quantifier auditor and alternative proof specialist check uniformity and independence. |
| 7 | Generalization and error analysis identify the weakest sufficient variant and the largest loss. |
| 8 | Reconciler and synthesizer resolve conflicts and isolate the first open step. |
| 9 | Kimi attacks the hard mathematical obstruction. |
| 10 | The author checks the notes and drafts a self-contained manuscript. |
| 11 | GLM and the other author family independently review identical manuscript bytes. They swap reconstruction and adversarial duties between panels. |

The host records full visible responses. It packs whole notes into the available input space, prioritizing the local postdoc, recent tests and the latest same-family postdoc from another panel. Truncated worker text carries an unfinished label. Empty responses, refusals and model mismatches contribute no text. When drafting fails, a panel can send working notes for criticism but cannot promote them.

The council schedules one matched pair of panels at a time. It allows up to 90 DeepSeek, 90 Inkling, 10 Kimi and 10 GLM calls. GLM has one concurrent slot and each other family has two. After an upstream outage interrupts a specialist stage, each panel can wait once for up to 60 seconds before the next stage. The wait uses no dispatch permit and cannot consume the review reserve. If the model stays unavailable, the council records skipped assignments and continues with the available notes. The next eligible assignment probes recovery. No automatic retries or substitutions. The four-hour ceiling includes 15 minutes reserved for review. A continuation records its own calls, parent and remaining allowance. The problems are public and the prompts reflect earlier research.

### Compare specialists

Run `melvyna bench rotations --checker deepseek --seed 20261221` to print a balanced schedule offline. Each row is a round and each column is a case. Keep the source bundle and settings fixed. For example, `melvyna run notation --problem notation.md --worker inkling --checker deepseek --live` dispatches one pair. This works for all five short specialist tasks. Each live task requires its own quota.

### Literature and notation

Full research runs a literature pass when given `--source` or `--arxiv-query`. A fresh instance of the author model examines the sources so both referee families remain independent. The host checks citations against supplied transcriptions and passes bounded notes to the two routes, postdoc and author. The blind reviewers see only the question, manuscript and original supplied sources. With neither input the strategist proposes search terms. Quick runs and closed-book pilots do no retrieval.

`--arxiv-query` sends only the operator's query to the public arXiv API. The host saves up to three metadata records in the journal and uses them again on resume. Check the linked search and literature files in the report for empty results, failures and citation checks. A failed lookup leaves full research free to proceed. A literature-only lookup with no usable material stops before generation. Treat all leads as unverified until the original source and application have been checked.

```sh
melvyna run research --problem question.md --arxiv-query "ti:pythagorean" --http-retry-budget 2 --live
melvyna run literature --problem examples/squares/problem.md --source examples/squares/source.json --hypothesis "x and y are real" --live
melvyna search "ti:pythagorean" --count 2 --out .melvyn/leads.json
```

The last command is a standalone metadata lookup. Use a fresh output path. It makes no model calls.

The checker matches a cited ID, version, locator and statement against a supplied [transcription](../examples/squares/source.json). Every required hypothesis must appear in the operator's repeatable `--hypothesis` arguments. Text without a versioned transcription remains unverified. A match establishes consistency with the transcription. The reader must still check the original and the application. For notation the host replays each whole-identifier rename in a unique quoted scope, checks reversibility and compares quantifier order. This lexical check cannot establish semantic equivalence.

### Computation, TeX and Lean

The built-in grid check uses exact arithmetic. For generated artifacts the host requires Docker with a preinstalled, trusted image pinned by digest in `MELVYNA_PYTHON_IMAGE`, `MELVYNA_TEX_IMAGE` or `MELVYNA_LEAN_IMAGE`. Use `repository@sha256:<64 lowercase hex digits>`. The entrypoint must be `python`, `pdflatex` or `lean` on the image's PATH. Bundle libraries and the Lean search path into the image. It must support UID 65534 and read-only execution.

`melvyna check lean file.lean` (or `python` or `tex`) uses no network or repository mount. Only the designated input file is mounted, read-only. The runner disables pulls, capabilities, privilege escalation and TeX shell escape. Limits are one CPU, 2 GiB RAM, 32 processes, 64 MiB scratch, 64 KiB combined output and 45 seconds. A missing image or runtime yields `unavailable`. There is no host execution fallback.

Formalization without a header proposes a target for review. With a trusted header, supply imports, optional open statements and a single one-line theorem ending in `:=`. The runner appends the proof body, checks for disallowed constructs and inspects `#print axioms`. This is a diagnostic. A trusted target comparison and independent audit remain necessary before adopting untrusted Lean output.

## Read, resume and assess

Run `melvyna history` offline for aggregate assignments, failures, missing results, campaign states and native activity. Use `melvyna recheck ID --slot opening --export` on a Professor-first **child journal** to reconstruct an old review pair without dispatching or altering the original decision. Other slots are `draft-0`, `draft-1` and `draft-2`. Inspect the exact packet, individual obligations and reports under `.melvyn/rechecks/ID/SLOT/`. The command requires both original receipts. It accepts one JSON value, optionally in a single Markdown code fence. Duplicated keys, extra prose, changed packets and incomplete reports fail the check.

Open `.melvyn/runs/ID/report/index.md` for outcomes, `summary.json` for per-call accounting and `evidence.json` for checkpointed drafts and objections. The SQLite journal references immutable objects by SHA-256. The original time limit continues through interruptions. Standard research allows two simultaneous calls and 90 minutes, reserving the final 15 minutes for review. Quick research has 20 minutes with five reserved. Research, council and campaign requests now ask for up to 128,000 output tokens per call, subject to model context and provider limits. Hidden reasoning can consume output allowance. Missing usage and prices remain unknown.

Use `melvyna report ID` to verify and export locally. Use `melvyna resume ID --live` after an interrupted run if quota remains. Completed calls replay only against identical packets. A pending dispatch remains charged against the limit and requires reconciliation. Two consecutive transport or gateway failures pause that model for 60 seconds. A provider wait hint or an explicit upstream outage can pause it on the first failure. Other models continue. Ordinary jobs can wait up to five minutes for a fresh assignment. After the bounded specialist wait, the council skips paused seats. A single completed review can identify a repair, but only two fresh passes on identical bytes can approve the revision. When a full research draft fails, the referees can critique surviving notes as partial work.

By default, transport failures do not trigger a new generation. An explicit `--http-retry-budget N` permits at most N separately journaled extra attempts for definite worker HTTP 502, 503 or 504 responses, respecting `Retry-After`. Without a hint the delay doubles from 60 seconds to a maximum of five minutes. The scheduler skips a retry if the requested wait exceeds five minutes or would consume reserved review time. It never retries a Professor call, timeout, connection loss, malformed response or possibly billed unknown outcome. Retry calls count toward the same call and time limits. Resume replays an already recorded retry without sending it again. Resume does not reopen terminal jobs. A different catalog or prompt version requires a fresh experiment. Each new run creates its own budget. Count earlier runs against any shared authorization.

## First Proof replay

### Seven-hour public campaign

For an exact [Batch 3 comparison](evaluation.md#matched-comparisons-with-ultramath-and-astra), replace the sample size and seed in the preview below with `--batch3`. This selects the ten corrected statements in order with routing seed zero. The option applies only to a new full campaign. The parent stores the selection for resume. It does not authorize a paid call.

New full campaigns use the Professor-first protocol. The [older collaborative protocol](runner-2026-12-25.md) remains available for existing campaign IDs. Never upgrade a running campaign or resume a child journal. The separate --direct comparison, solve, workshop and worker-only controls retain their own budgets and prompts.

**Preflight before any new authorization.** Check account rates, context and output support for the pinned IDs and the separate project allowance. The model list does not certify prices or balances. The four price arguments attest to conservative Astra input/output and Sol input/output USD per million. This preset rejects any other values. Reprice the preset and rerun tests if these bounds are insufficient. Unknown paid context metadata leaves the configured limit in force. Confirm at least 501 project calls for ten cases, with sufficient token and time quota. Catalog discovery and optional pinned downloads use the network. A preview generates no text.

~~~powershell
.\firstproof-seven-hours.cmd --full --fetch --sample-size 10 --seed 42 --usd 100 --confirm-prices 16 60 4 15 --project-calls 501
~~~

Omit the seed on preview for a new random draw, then copy the printed seed into the launch. Verify the fingerprint, model availability, sample order and quota. Only after separate authorization for that draw, run the same command with --allow-openai --live. No past allowance carries over.

| Reservation | Bound |
| --- | --- |
| One opening | 32,000 input and 128,000 output at $16/$60 per million, $8.192 |
| Ten openings | $81.92 |
| One shared conditional continuation | Three Sol xhigh calls at 96,000/40,000 and $4/$15 plus one Astra max at 96,000/128,000 and $16/$60, $12.168 |
| Ten-case maximum | $94.088 of $100, leaving $5.912 unallocated |
| All 30 | $257.928 and 1,501 project calls. Omit sample and seed. |

Three queues use the saved draw order. New runs allocate up to 90 minutes per case, capped at seven hours divided by the length of the longest queue, less 30 seconds per case for overhead. Ten cases get 90 minutes each. Thirty get 41 minutes 30 seconds. Three minutes are protected for writing and five for review. The opening may use up to 25 minutes and other calls up to 15 minutes within those limits. These are ceilings. A slow opening can leave little time for later work. Resume uses saved timings. Workers use high effort, up to four concurrent requests per case, 96,000 input units and up to 128,000 output tokens. Serialized UTF-8 size is a conservative input proxy. Shorter contexts reduce output reservations before dispatch. A statement or review manuscript that does not fit is never shortened. New campaign handoffs record included and omitted whole notes by digest. Full receipts stay private.

For a new expanded campaign add `--team` and change the quota to `--project-calls 514` for ten questions or 1,534 for thirty. Standard project maxima are 50 times the case count plus one. Expanded maxima are 51 times the case count plus four. The OpenAI reservation is unchanged. The expanded fallback includes a separate synthesizer and raises the author family's concurrent limit from two to four. A shared follow-up adds one bridge proof attempt, one countermodel search and one Kimi reassessment by assignment ID. A missing or repeated disposition leaves the assignment open. Never repeat `--team` on resume.

1. Freeze the exact question, draw, routing seed, catalog, prompts, assignments, bounds and shared reservation. Each case opens with one stateless gpt-6.3-astra max attempt. Its only user input is the question. It supplies no evidence of blocker eligibility.
2. The other active family and GLM 5.4 independently inspect the same exact candidate and question. Each must reconstruct the hardest step and disposition every obligation. Unresolved sources, cyclic dependencies, missing checks or disagreement prevent promotion. Two passes only establish a reviewed candidate awaiting human grading. Human acceptance and Lean checking require separate evidence.
3. Otherwise the assigned author family runs constructive and adversarial tracks of 16 specialists each. Inkling and DeepSeek alternate by seeded case order. Two Kimi postdocs, a builder and a tester feed a fresh Kimi diagnosis. Teams challenge the unverified opening and findings. This profile uses no native coordinator. The first qualifying case can reserve the shared continuation. Kimi must try a precise hard obstruction with dependencies, two different failed methods, a countertest, no routine prerequisites and no ready alternative. After two Sol attempts Kimi must recheck the same question before Astra. Sol can integrate the result. No automatic paid retry.
4. A draft and up to two new attacks and rewrites integrate partial work. Each complete version needs two fresh reports. Missing calls, contradictions and unverified steps remain in the private case evidence. A model can omit a dependency, disguise attribution or miss an equivalent premise. Inspect the mathematical proof independently.

Under .melvyn/firstproof/ID read results.md, linked case evidence.md files, plans.json and state.json. Each journal records requests and reservations before I/O. Unknown calls retain their full charge allowance. Resume reuses the saved sample, original deadline and continuation owner. A changed plan fails closed. For older campaigns use their original spending flags without the new confirmations.

~~~powershell
.\firstproof-seven-hours.cmd --resume ID
.\firstproof-seven-hours.cmd --resume ID --full --allow-openai --usd 30 --confirm-prices 16 60 4 15 --project-calls 501 --live
.\firstproof-seven-hours.cmd --resume ID --grades .\scores.json
~~~

Give graders only blind/ after checking anonymity. Copy grading-template.json to scores.json and supply two independent human C/E/A scores per opaque ID or an empty array for missing grades. See [evaluation](evaluation.md). A mathematical blank scores zero. Blocked cases and missing grades remain separate. All three public batches overlap prior research. See [pinned import provenance](runner-2026-12-25.md).

### Separate pilot comparisons

```sh
melvyna bench fetch
melvyna bench plan --three-family --compact --effort low --out .melvyn/compact.json
melvyna bench run --manifest .melvyn/compact.json --live
```

Fetch downloads only pinned public inputs and the baseline prompt. Planning discovers the live catalog and freezes the seed, case order, roles, exact questions, effort, concurrency and caps. Execution recomputes the manifest before dispatch. Version 6 requires GLM and the other author family for each draft. The standard profile allows 36 calls. The compact profile allows 24 calls and 60 minutes with no revisions. These are limits per block. Count previous runs against a shared authorization. The [protocol](evaluation.md) defines all arms and grading scales.

New benchmark plans default to low effort and `--parallel 4`. Up to eight concurrent requests are configurable. Values of one or two preserve serial arm order, with paired calls limited by that setting. Higher values overlap independent arms within one shared semaphore and SQLite reservation limit. Use `--parallel 2 --effort provider` to match the initial concurrency and reasoning settings. For the three-request scoped diagnostic, plan with `--suite firstproof-quotient --councils R --quick`.

Give graders only the completed `report/blind/` bundle. Copy `grading-template.json` and add an array of independent scores for each anonymous ID, e.g. `[{"C":0.5,"E":1,"A":0}]`. Keep an empty array for missing grades. Run `melvyna bench score ID --grades FILE`. Scores go to `report/human-scores.json`. Provider failures remain separate from mathematical blanks. Any identity embedded by a model needs review before sharing.

## First Proof workshop

Use this diagnostic to see whether students can improve or refute a postdoc's proposal. It selects the full [Batch 3](https://1stproof.org/third-batch.html) questions 5 and 8. A plan freezes two independent panels per question. F uses DeepSeek as author, R uses Inkling. Each panel starts with a constructive and a skeptical attempt. Kimi identifies the surviving claim, checks its proof, corrects an error and sets construction and stress-test assignments. Two fresh instances of the author family take those assignments in parallel. The author then drafts for the other family and GLM to review independently.

```sh
melvyna bench fetch
melvyna bench plan --suite firstproof-workshop --seed 20261223 --out .melvyn/workshop.json
melvyna bench run --manifest .melvyn/workshop.json --live
melvyna status RUN
melvyna report RUN
```

Use a fresh plan filename. There are at most 32 requests, four in flight by default, with 90 minutes total and 15 reserved for review. Version 8 uses 16,384 output tokens for the exploratory work and 24,576 for each draft and review. Version 7 used 16,384 throughout. One empty route can no longer erase its companion. A failed draft with surviving notes permits a critique of those notes only. The panel stays partial even if both readers like the notes.

`status` reads the local journal without exporting or dispatching. In the report, follow **Initial independent attempts**, **Postdoc and student contributions**, and **Artifact** in order. Check the objections below the links. Only the anonymized question and candidate belong in the blind grading bundle.

### Continue a frozen panel

If reviews ran out of room, this command requests two fresh blind reports on identical candidate bytes. It preserves the author exclusions, uses a shorter review prompt, allows 24,576 tokens per review and records a separate audit. No original score or receipt changes.

```sh
melvyna run audit --from-workshop RUN B3-prob-005_F --live
```

For new research, prepare an operator-checked [blocker](../src/melvyna/domain.py) that names the exact mathematical gap, two failed methods, countertest and independent diagnosis. The continuation recovers the question and the completed construction and test responses from the named panel. The two original receipts must match their assigned author. Kimi makes a fresh attempt. The author family stays fixed so its counterpart remains available for blind review. With no usable Professor feedback the students work on Kimi's assignments. The following worker-only command allows ten new requests.

```sh
melvyna run research --from-workshop RUN B3-prob-008_R --blocker gap.json --live
```

For **one separately authorized feedback-only consultation**, add `--allow-openai --professor-feedback-only --usd CAP --price-ceiling INPUT OUTPUT --professor-output TOKENS` to the research command. Supply the authorized dollar cap and conservative rates per million tokens. This variant allows up to 12 new requests including the consultation. The Professor receives the curated blocker alone. It is instructed to leave the solution to the workers. The runner accepts a bounded mathematical diagnosis and task list, checks the allowed fields and passes the same feedback to the two students, Kimi and the author. A schema cannot certify that the prose contains no solution. Inspect the linked feedback when interpreting the trial. Referees receive only the original question and candidate, plus any declared source material.

The feedback-only flag applies to this invocation. Ordinary authorized research still asks the Professor to attack the obstruction and give detailed feedback even when stuck. Look for `feedback-1.md`, the student and postdoc contributions and the two independent reports. Missing or malformed advice cannot approve a claim or authorize another paid attempt.

### Comparing advice with an earlier research consultation

Only for a separately authorized comparison, add `--feedback-comparison PRIOR_RUN` to the feedback-only command. The prior run must own the exact question's original lock and have a completed research consultation. Its advice stays out of the new packet. The runner preserves the original lock and creates one additional exclusive feedback lock for this question. A different run ID cannot open another slot. Kimi's assessment and all spending checks still apply.

If the original lock interrupted a feedback-only run before any Professor dispatch, add `--continue-diagnosis BLOCKED_RUN` to the comparison with otherwise identical arguments. This verifies the frozen manifest, request and receipt and logs the source of the reused diagnosis. It neither replays the Kimi charge nor changes the original journal.

### Parallel Sol postdocs for the hyperfield experiment

Run `python examples/hyperfield/postdocs.py` for an offline plan. Its [curated packet](../examples/hyperfield/packet.json) contains the problem, two failed arguments and four distinct assignments. Only with an explicit new OpenAI allowance, add `--live --allow-openai --usd CAP`. Check current pricing first. Four GPT-6.2 Sol xhigh requests reserve $2.912 at $4/$15 per million with 32,000 input and 40,000 output tokens each. The cap covers this batch alone. Deduct other reservations from the session allowance first.

The script checks the OpenAI catalog, writes receipts to `.melvyn/sol-replays/SHA` keyed by the batch digest, and refuses to overwrite a previous batch. This separate experiment does not enter the Open Math OS rotation or local journal usage totals. Use `melvyna run audit` on a frozen candidate for blind review.

## Connected research

The private `report/memory.json` contains the question digest, assignment ID, model, full note, text digest, reported gap and dependency links. `supplied` lists what was sent. `uses` records only cited IDs that were actually supplied. A matching whitespace-normalized claim or a contributor's `REPEATS` reference to a supplied note redirects the next council specialists to a strengthening and a counterexample test. This costs no extra calls. Duplicate detection can miss paraphrases. A match does not certify mathematical equivalence. Referees never receive the board.

Continue a single-question council with the same exact statement. The runner verifies completed Kimi receipts for panels with the selected author family, preserving the other family for blind review. It imports the prior council's Professor assignments when available. The first command below uses only project workers. The second illustrates an explicitly budgeted exchange, with example rate ceilings in USD per million tokens. Verify ceilings and authorization before running it. Choose one command per experiment.

```sh
melvyna run research --from-council RUN --author inkling --blocker gap.json --live
melvyna run research --from-council RUN --author inkling --blocker gap.json --allow-openai --sol-price-ceiling 4 15 --price-ceiling 16 60 --professor-waves 2 --usd 20 --live
```

Use `--problem FILE` instead to start fresh. Sol requires `--sol-price-ceiling INPUT OUTPUT`, `--allow-openai`, a qualified blocker and a positive aggregate `--usd` limit. Omit `--price-ceiling` for Sol without the Professor. The runner checks the OpenAI catalog for `gpt-6.2-sol` and uses xhigh effort and 40,000 output tokens. Sol receives the exact statement, obstruction and selected mathematical notes. The two Sol calls develop and strengthen Kimi's work. Kimi then checks both results. Each authorized Professor wave allows one more Sol response after the two student tests and before Kimi's reassessment. At the example ceilings four Sol calls and two Professor calls reserve at most $19.296 together. The runner adds 90 minutes for the Sol exchange and one hour per Professor wave to the ordinary research deadline. These are scheduling allowances. A dispatched OpenAI call can outlast them.

The author, repair author, students, Kimi and any assigned Sol receive the current complete task list. Check `feedback-N.md` and the task outcomes in `summary.json`. Before another Professor wave, both students must return usable findings, any assigned Sol response must complete, and Kimi must confirm the obstruction, record a disposition and reason for each task ID, and pose a changed question. This checks coverage. It cannot establish that a proposed answer is correct. If required derivations cannot fit together, the runner records the handoff failure and proceeds toward drafting with available material.

## Exceptional consultation

The following rules apply to standalone mixed research. The full First Proof preset has its own bounded opening and continuation. Standalone Professor calls use the remaining scheduler deadline. The host checks budget and time before dispatch. An outstanding call can outlast the review reserve. Reconcile it before considering any separately authorized retry. Mixed research requires all of `--blocker FILE`, `--allow-openai`, a positive `--usd` cap and `--price-ceiling INPUT OUTPUT` in conservative USD per million tokens. The blocker JSON follows [Blocker](../src/melvyna/domain.py). The operator attests to mathematical necessity and independent diagnosis. The host checks two distinct failed methods, a countertest, no routine prerequisites, no ready alternative, remaining time and budget. A local reservation keyed by the exact problem digest rejects duplicate consultations across runs. Resuming a mixed run also requires explicit OpenAI permission.

Use `--blocker FILE` alone with `run research` for a worker-only mathematical intervention. Kimi K3.1 Pro tries to resolve the gap and supplies its argument to the author. A qualifying BLOCKED response is necessary for escalation. Feedback-only and ordinary single consultations receive the curated blocker alone. Multiwave, Sol-assisted and council continuations in research mode also send selected mathematical findings to the Professor from the first wave. Later waves include the narrowed question, latest complete findings and recent task history. Earlier rounds can be omitted to fit. Kimi never grades its own work.

The Professor defaults to the [128,000-token maximum](https://developers.openai.com/api/docs/models/gpt-6.3-astra) from the first wave. An explicit lower ceiling still doubles on subsequent authorized waves up to that maximum. The runner requests [streamed Responses](https://developers.openai.com/api/docs/guides/streaming-responses) with storage disabled. Interrupted output is saved separately from usable feedback. Only provider-reported usage counts as known. Hidden reasoning and unsent text cannot be recovered from a gateway failure.

After an exhausted allowance or timeout, the students attack a narrower subproblem and Kimi checks the result. See `recovery-N.json` for the revised question and findings. A confirmed exhaustion may lead to another authorized wave after reassessment. A timeout, broken connection or HTTP 524 stops paid dispatches and retains the reservation for reconciliation. No empty task list is sent as feedback.

For standalone mixed research, check the effective input ceiling in the frozen plan. At $16/$60 per million a 128,000-output consultation reserves $8.192 with 32,000 input units or $9.216 with 96,000. These are illustrative upper bounds. Confirm prices independently.

Only an explicitly authorized hard obstruction can use multiple waves. With --professor-waves 4 --professor-output 16384 the maximum outputs are 16,384, 32,768, 65,536 and 128,000 including reasoning. At 96,000 input units per request and $16/$60 ceilings the total is $20.70528 before any Sol work. Each wave requires renewed Kimi confirmation and sufficient time and money. Do not use this option for calibration.

## Platform access

In Open Math OS use Settings → API keys → Platform API. Save the single `nuc_oc_` key in the ignored `.secrets/platform.txt` or set `OPENMATHOS_PLATFORM_KEY`. This credential acts across teams. Keep it out of chat and separate from project inference.

`melvyna doctor` checks location offline. `melvyna platform --team "TEAM" --project "PROJECT"` checks the named project and reads Ultramath availability using orgs, org_projects and model_catalog. The defaults are Costa Rica and melvynA. That catalog does not predict direct inference uptime. No project file reads, VM wake, chat or model generation occur.

## Unattended Erdős 200 campaigns

Run from the repository root in a separate PowerShell window. Keep the computer awake and leave the process running. Codex can close.

```powershell
.\.venv\Scripts\melvyna.exe autonomous --erdos-200 --hours 12 --rounds 3 --live
```

Omit `--live` for an offline overview. Defaults allow three councils with up to 200 calls each. Add `--students-200` for 230 calls each. Only the first council searches arXiv. Follow-up panels receive the last three distinct excerpts for their author family. The director compares whitespace-normalized text, so paraphrases may repeat. A candidate, no usable replies, no distinct council findings, or the dispatch deadline can end work early. In-flight requests can overrun. The runner does not certify a proof.

For one connected research exchange after the first council, supply a curated `--blocker FILE` as described under Exceptional consultation. The exchange uses Inkling's council branch. Add `--allow-openai --usd CAP` with verified `--sol-price-ceiling INPUT OUTPUT` and/or `--price-ceiling INPUT OUTPUT` for Professor access. Set `--professor-waves 2` for up to two qualified waves. The cap applies to the single exchange across the campaign. Open Math OS activity uses its own quota. Existing consultation locks still apply. Check outstanding charges before enabling paid calls. The offline overview does not validate provider availability or reservation totals. Live preflight checks the plan before the first council.

Read `.melvyn/campaigns/ID/report.md` for findings, reservations and links. After interruption run `melvyna autonomous --resume ID --live`, adding `--allow-openai` for a mixed campaign. This preserves the original deadline, flags and cap. Resume the campaign only, never launch a simultaneous child resume. A completed campaign stays closed.

### Six-hour continuous preset

New continuous campaigns let dispatched model calls finish without a local
generation timeout. A timed campaign still checks the deadline and stage
reserves before starting work. A slow response can therefore arrive after
the deadline, and a stalled connection can hold a slot indefinitely.
Discovery and literature lookups remain bounded. Provider failures, output
limits and empty responses are still possible. Inspect pending journals
before considering an interruption. Never replay an uncertain dispatch.

Older timed campaigns retain their original limits unless the operator uses
`melvyna autonomous --resume CAMPAIGN --no-request-timeout --live` while
the runner is stopped. This records the change in the parent state for
future calls. The original campaign deadline and frozen child requests stay
intact. Mixed campaigns still require their original provider authorization.

Run `.\erdos-six-hours.cmd` for a credential-free preview. Add `--live` after checking quota and rates. This runs for up to six hours with no Astra opening, a $50 OpenAI cap, $38 for up to four qualified Astra waves and $12 for Sol. Open Math OS quota is separate. The process can run without Codex. Keep the terminal open and the machine awake.

### Professor-first Erdős 200

Use the continuous launcher for a new indefinite campaign. The first command previews the plan. The second authorizes the live run. Use the third only to resume the saved campaign after interruption.

```powershell
.\erdos-continuous.cmd
.\erdos-continuous.cmd --live
.\.venv\Scripts\melvyna.exe autonomous --resume CAMPAIGN --allow-openai --live
```

The launcher sets `--professor-first --until-stopped --sol-supervision`, 20 panels, parallelism 10, the weighted blocker and a $100 total OpenAI cap. It uses $16/$60 for Astra and $4/$15 for Sol per million input/output tokens. Check [Standard rates](https://developers.openai.com/api/docs/pricing) and any project premiums before launch. Discovery cannot verify prices or balances. Private Platform projects are optional and off in both launchers.

The opening reserves $8.192 for 32,000 input units and up to 128,000 output tokens. New continuous runs freeze the [scope audit](erdos-200-campaign-audit.md), source summaries, exact endpoint counts, a public arXiv metadata refresh and local graph evidence before inference. The search sends a fixed public query only. Abstracts are unverified leads. A search failure leaves the curated brief available. Inspect `research-memory.json` and `opening-research.json` under the campaign ID. An oversized refresh is omitted from the opening first. First Proof stays closed-book.

The first inference sends the exact question and the brief to GPT-6.3 Astra at max. Two blind referees check a complete proposal. An interrupted opening retains its reservation and cannot be repurchased on resume. The $100 plan allows up to seven further Astra calls at $9.216 and 27 Sol calls at $0.984. A full exchange uses two Sol attempts, a fresh Kimi check, one eligible Astra call and up to one Sol follow-up. The scheduler protects still-affordable full waves. Reservations are never recycled from usage estimates.

The launcher opts into **Sol supervision** for new focused campaigns.
After three completed councils with manuscripts, Sol makes two independent
attempts on the mathematical record and a third call compares them. The record
contains the question, elementary bound, principal tests, available propositions
and structured Kimi findings. Neither attempt sees the other. The synthesis
records the strongest surviving claim, overlapping work, gap, priority and
next test. The latest gap and test per route may enter later research as
unverified advice. Sol cannot close or promote a task, vote, or authorize Astra.

Each batch needs $2.952 of surplus after protecting all affordable full
exchanges. At these ceilings the opening, seven full exchanges and two
batches cost at most $99.272. Six completed councils can therefore get six
additional Sol calls. With one qualifying exchange that reaches Astra, this
would give eight Sol calls before the optional ninth follow-up, compared
with two in the [interrupted campaign](erdos-200-expert-audit.md). Sol
attempts that do not reach Astra can reduce the number of affordable batches.
Pending paid receipts prevent new supervision. Its three calls are serialized
and journaled. An unusable attempt stops that batch. An invalid synthesis
changes no priority. A resume retains its original policy and budget.

There is no campaign deadline or local inference timeout in this preset. An explicit `--request-seconds` with `--until-stopped` sets a per-call limit. A timeout after dispatch can leave an unknown charge. Provider limits, a reviewed root candidate, five foreground councils without new contributions, exhausted obligations or unavailable providers can still stop work. Ctrl+C pauses the campaign. Resume the parent only. Starting the launcher again creates a new campaign and a new budget. The cap does not auto-renew. Worker research can continue after the OpenAI allocation is spent.

### Completion and shared evidence

Without `--students`, each side starts one Kimi mathematical attempt alongside four specialists. The skeptic sees the analyst's work. The other specialists derive an estimate, apply a named source or prove or challenge the key lemma. The second Kimi on each side sees both sets of findings. One tries to close the proof and the other attacks and repairs it. A builder and tester then work from their side's Kimi response. Kimi uses high effort when offered. Both sides feed one manuscript, with at most two fresh attacks, two rewrites and six blind reports. This gives at most 27 calls per pair, 270 per ten-pair rotation before exchanges. GLM has one review lane. During paid calls further pairs can use all but two slots at parallelism four or higher. Those pairs cannot start paid calls. Explicit `--students` retains the wide layout and its prior scheduling policy.

#### Focused mathematical agenda

New focused campaigns freeze math protocol 2 and expert protocol 1. In each
ten-pair cycle the two author families each take two [fixed-step signed
tests](erdos-200-signed.md), two independent arithmetic rigidity attempts
and one challenge. The first fixed-step slot takes the opening crux when
available. Challenges first draw from eligible Professor assignments and
otherwise test [cancellation across supports](erdos-200-grouping.md).
Both sides share an acceptance test and use different questions. A returning
family gets its prior draft, objections and previous test when available.
The wide layout, frozen proof pairs and earlier manifests retain their agendas.

The Kimi questions in `followups.json` are proposed tests. They do not create assignments. Each Professor prompt asks for a single priority with complementary proof and counterexample work. The exchange dossier uses two specific failed arguments and a countertest from a completed Kimi attempt and a response on that same side. The historical weighted blocker cannot substitute for those attempts. Repetition, missing coverage, unclassified partial work and missing evidence prevent automatic escalation. A new Kimi diagnosis must still confirm a hard blocker before paid work. Repeated mathematical questions cannot purchase a fresh exchange in this mode.

The foreground director considers every completed council once, including
work completed during an exchange. A temporary paid-provider outage holds
the nomination. Creating an exchange links it back to the source council.
With Sol enabled, both development calls must succeed and a second Kimi
attempt on their arguments must confirm the blocker before Astra. The single
opening has its own authorization. No council can dispatch Astra directly.

Whole successful notes are interleaved by role and side under the receiving model's request limit. The manuscript, objections and proof packet take priority. Check `notes/<slot>` for included slots and hashes of omitted notes. Returned cards still identify their receipts and exact source offsets. The author identifies the mathematical change inside DERIVATION using `DELTA: PROOF`, `REFUTATION`, `REDUCTION` or `REPEAT` and a reason. A repeat or a previously seen proposition and derivation with only reporting changes skips optional lemma review. This comparison cannot detect every paraphrase. Complete candidates keep the full review path.

Read `mathematical_work.principal_routes` in `progress.json` alongside the
assignment counts. The opening crux and independent tests can have no inherited
assignment ID. `nominations` shows each decision or wait reason, `supervision`
shows batch outcomes, and `pending_consultations` lists qualified exchanges
without an Astra dispatch. A pending entry is an inspection record with no
automatic retry. Check `obligations.json` and `mathematics.md` for the actual
arguments, receipts, failures and tests. Neither a label nor a response count
establishes a mathematical advance.

For timed runs the minimum council window is 1,890 seconds, including 480 for integration, 300 for drafting, 900 for review and 30 for export. After a third partial draft, unused review slots can check a separable lemma. A vote on that lemma leaves the parent open.

The four required partial headings may stand alone or end in a colon.
Only a formatting-only article wrapper may surround them. The manuscript
and complete-candidate rules are unchanged. A reported missing definition
can trigger one targeted repair within the existing 27 calls if three seats
remain after the two lemma reports. A changed argument receives two fresh
blind reports. The initial review stays private and its votes cannot carry over.

Run `melvyna endpoint-scan` for the exact local control. The older rotation included 88 finite covering tests, comparing two bins per pair. For each unit class it checks proper factors through both the square and eighth-power cutoffs. This differs from testing divisibility alone when a term equals the tested prime.

Adding `--live` to `endpoint-scan` requests one fresh private project and one standard DeepSeek chat with a fixed numerical task and a 180-second observation window. Compare `comparison.json` with the private trial history. An execution tool event and a matching answer are separate observations. The prompt requests CPU limits. The runner cannot enforce those limits on the Platform. No arbitrary returned code runs locally. A cap refusal requires available private capacity. Avoid deleting projects to make room.

The separate `--ultramath-synthesis` option allows one extra private swarm and a direct reconstruction after a productive DeepSeek foreground pair with over 2,850 seconds left. Both outputs must complete and fit. Only the confirmed DeepSeek answer can return as an unverified lead to that family on the same obligation. The separate Inkling reconstruction stays private. A pending marker prevents automatic replay. In indefinite mode the swarm requests 60 minutes without a local observation cutoff.

### Public replay and native diagnostics

After `melvyna bench fetch`, run these independently. Omitting `--live` still discovers models for the pilot. The synthesis preview only reads its source journal.

```powershell
python -m melvyna.pilot samples --live
python -m melvyna.pilot paired --live
python -m melvyna.pilot native --live
python -m melvyna.synthesis PAIRED_RUN_ID --live
```

The historical public pilot uses the full Batch 3 hyperfield statement. The direct control draws two independent samples per author. The paired run caps at 18 calls. The native arm creates a fresh private project in Costa Rica and four chats, requests DeepSeek at max with the same member guidance and stops unfinished work after about seven minutes. Chats share a project, so complete isolation is unverified. New synthesis requests eight members for ten minutes at high effort with three minutes of polling allowance. It sends the same bounded card packet to a fresh Inkling context. Use the [single-question instructions](operations.md#use-ultramath-on-one-question) for a new trial. Inspect `.melvyn/native/TRIAL/` for inputs, catalog, session history, coordinator usage and stop evidence. A stop request alone cannot establish termination. Never automatically repeat an uncertain dispatch.

### Inspect and recover

For a paused continuous campaign, run `melvyna campaign-index CAMPAIGN`
offline. It verifies the saved manifest, request fingerprints, receipts and
checkpoint objects with read-only SQLite connections. The private
`.melvyn/audits/CAMPAIGN/report.md` and `index.json` preserve the original task
snapshot alongside the journal projection. A review is indexed under the
manuscript bytes actually dispatched. A received verdict can differ from the
strict parser's decision. A dispatch without a terminal checkpoint stays
uncheckpointed. No command here authorizes a retry or a billing adjustment.

For the multiscale opening and follow-up, `python examples/erdos200/audit_routes.py CAMPAIGN`
also extracts the complete relevant sections into `A.md` and `B.md`, checks
source identity and omissions, and builds `math-index.json`. This script is
specific to manuscripts with these sections. It refuses to replace a different
frozen packet. The compact JSON files include the elementary bound, candidate
argument, objection list and next test. Only the exact Markdown bytes were
submitted for the offline reviews. Attaching a report by digest does not
verify the mathematics. Keep these files private.

#### How to read the assignment ledger

New continuous campaigns carry evidence protocol 1. The focused agenda starts from the opening crux or the fixed-step test. The focused
pair uses a skeptic in place of the enumeration seat. Computation has no
dedicated scheduling weight and rotating slab examples are omitted. Use a
finite check to test a specific inference, then return to proof or refutation.
Older snapshots are
projected conservatively. A historical resolution or a recorded local pass
without matching acceptance evidence remains open for rechecking. Read the
four task fields separately.

| Field | What it records |
| --- | --- |
| `work_state` | Queued, assigned, attempted, blocked or complete |
| `evidence_state` | None, partial, candidate, counterexample or computation |
| `review_state` | Not requested, pending, passed, failed or not required |
| `mathematical_disposition` | Open, resolved or refuted for this scope, stale or duplicate |

The active queue holds at most four obligations. A new proposal needs an exact
parent gap, implication, acceptance test, necessity or sufficiency, and a
reason existing tasks do not cover it. Conflicts and incomplete proposals wait
for triage. Eligible backlog entries fill vacancies in priority and registration order.
One matched pair takes one priority. A task stops after two distinct manuscript
attempts until its statement or concrete test changes. Receipt failures and
missing coverage are recorded separately. A council must state a disposition
and reason for its obligation and any inherited contract it uses.

For new continuous campaigns, four older assignments have explicit
[routing annotations](../src/melvyna/erdos_program.py). They cover the
uniform truncation, the slab cover, the restricted signed estimate and its
rough-integer countertest. Each annotation requires a match to the source
receipt and the entire original proposal. It supplies mathematical context
only. The acceptance test and both review requirements remain unchanged.
The earlier focused agenda also offered four second choices and deferred
ten older lines. With expert protocol 1 only the signed high-conductor
assignment from these 18 source tasks remains eligible by default. The other
17 remain open and deferred with their evidence and tests. Rough witnesses,
slab covers and filter audits support concrete proof dependencies. New
Professor proposals still pass through the normal triage and review gates.
A fresh checkout can have fewer local receipts. Check
`open_task_routing` in the health report to distinguish active work,
eligible backlog, deferred work, blocked attempts and proposals awaiting triage.

Both lemma referees receive the original question, the same standalone text
and the same scope test. They separately report correctness and whether every
part of that test is met or refuted. Closure requires agreement with the
author's disposition and matching source and review receipts. Two votes on a
narrower lemma leave the assignment open. The root gate checks a separate
complete manuscript against the original question. Neither gate certifies
formal correctness.

The [elementary bound](erdos-200-target.md#elementary-bound) stays visible at
the top of the report. Revisions declare the coefficient, quantifiers, cases,
hypotheses and dependencies they retain or change. Unexplained regressions
keep the prior version in place. This check compares declarations and a few
known text patterns. It cannot detect every hidden assumption. An oversized
handoff drops only optional background with an omission record. If the
selected derivation still cannot fit, the runner records the failure and
requires decomposition.

#### Status and reconciliation

```powershell
melvyna health CAMPAIGN
melvyna professor-status CAMPAIGN
melvyna frontier CAMPAIGN
melvyna theory CAMPAIGN
melvyna usage
melvyna resume CAMPAIGN --allow-openai --live
```

The two status verbs show the same local dashboard, including pending journal rows. `usage` aggregates the local live journals. The campaign folder holds `state.json`, `progress.json`, `theory.db`, `frontier.json`, `theory.json`, `mathematics.md` and a linked `report.md`. Snapshots refresh after stages. A successful intervention means a parsed task-bearing answer. The dashboard records a full candidate separately from worker notes and call volume. Only a reviewed resolution of the root question can stop a campaign as a candidate. Known charges come from operator evidence. Usage-based estimates use the configured ceilings. Unknown charges retain their full reservation.

Resume the campaign ID, never a child journal. A crash with a pending dispatch quarantines that stage. Unknown paid outcomes block further spending on that assignment while independent research continues. After checking the provider account, record the actual charge for a finished stage with a non-secret reference, for example

```powershell
melvyna reconcile CAMPAIGN --run RUN --slot consult --billed-usd 0.00 --reference PROVIDER_RECEIPT
```

Use zero only for confirmed zero billing. This immutable annotation cannot refund a reservation, retry a generation or erase a lock. A charge exceeding the ceiling blocks new paid planning. An interrupted campaign retains its original deadline and authorizations. Completed campaigns stay closed.

### Theory and research continuity

See the [weighted-conductor program](erdos-200-weighted-program.md) for the exact unverified reduction, pinned Professor derivation, associated assignments, Sol audit and open tests. New continuous campaigns seed a local graph from curated results, the verified historical journal where available and non-running sibling graphs, including paused snapshots. Each node has provenance, premises and a status. Corrections and refutations invalidate recorded dependents. Unreported mathematical dependencies cannot be inferred reliably. The legacy archive of excerpts remains available for older workflows. Each continuous council freezes a common corpus and one obligation for both teams. The two teams use the same author family within a pair, rotating together across cycles. Both synthesis postdocs see both sides' findings. Exchanges receive the shared evidence and current obligation. Blind reviewers receive the target and anonymous candidate alone. Two independent passing reports record a review milestone only. They cannot establish truth, originality or a Lean build.

In the wide layout the group labels use initial weights of 40% development, 20% open obligations, 15% verification, 15% alternatives and 10% computation. Distinct reviewed results increase a group's share. Stalled groups rest for ten pair indices. A Professor assignment receives a stable ID, constructive and adversarial teams, Kimi oversight and a record of attempts. A reported resolution requires further review. A changed Kimi gap, new student evidence and a fresh confirmed hard mathematical diagnosis can qualify a subsequent exchange. Model IDs, panel numbers and run IDs alone cannot unlock repeated spending. Similarity is heuristic. Ambiguous requests never receive automatic paid retries.

Worker preflight measures serialized UTF-8 bytes against discovered windows with output and framing reserves. Paid discovery verifies pinned IDs and records any reported window. Missing paid context metadata leaves the conservative authorization ceiling in force. Byte accounting is exact for the serialized body and conservative for token counts. Complete arguments stay local. The handoff can drop uncited background cards and split explicitly labeled self-contained lemmas with a lossless reconstruction check. Mathematical independence still needs review. An indivisible argument beyond the available ceiling is recorded for decomposition. Historical campaigns retain their existing workflow on resume.

For new focused paid requests, the ceiling is the smaller of 96,000 bytes
and the available discovered window after reserves. When ordinary JSON is
too large, the runner can index repeated text once and put exact UTF-8
sections below the index. It reconstructs and compares the packet before
use. The selected derivation and explicitly cited findings stay intact.
Inspect `packing/consult` and `context/consult` for the payload digest,
omissions, actual size and limit. If mandatory material still exceeds the
limit, the runner saves the complete undelivered packet locally. The
[historical replay](../examples/erdos200/replay_escalations.py) makes no
requests and has no authority to reopen a campaign.

### One frozen Erdos 200 proof pair

With the private audit and its verification manifest present, run
`python -c "from melvyna.proof_pair import prepare_pair; print(prepare_pair('CAMPAIGN_ID'))"`
using the audited campaign ID. Use the returned digest in the offline preview.

```
melvyna autonomous --erdos-200 --continuous --postdocs 2 --parallel 4 --hours 2 --proof-pair SHA256
```

This starts no inference by default. The pair shares the reviewed mathematics and
the signed cancellation obligation. It skips inherited campaign memory and stops
after the first pair. A proof for B=1 alone leaves the uniform claim open.
Live work requires separate authorization and provider checks.
