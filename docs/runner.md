# Running melvynA

Use the [quick start](../README.md) from the repository root. All examples below assume the virtual environment is active. Alternatively prefix each command with `uv run --locked`. The CLI writes UTF-8 artifacts to `.melvyn/`. They include the supplied text, drafts and worker replies. Treat this directory as private research data.

## Solve a question

`melvyna solve question.md` discovers the catalog and previews the question hash, seats and limits. Append `--live` to send the question to project models. The default uses DeepSeek at high effort. Use `--author inkling` to swap the writing and reconstructing families. GLM 5.4 independently tries to refute the manuscript. A qualified `--blocker gap.json` enables a Kimi attempt. This entry point has no OpenAI dispatch.

Two independent calls within the author family try construction and falsification. A single author must join the strongest arguments into a complete answer. Incomplete work goes directly to a fresh attempt on the missing step. Objections to a full draft go to the same repair process. Up to two fresh attempts and rewrites are available. Each complete revision requires two new independent reports on identical bytes. A repeated unchanged draft stops the cycle. The maximum is 13 project calls, or 14 with Kimi. Time and context limits may stop work earlier.

Open `.melvyn/runs/ID/report/index.md`. A candidate links to the exact reviewed body. Unsolved attempts remain in the private evidence journal. Use the [control pair](../examples/olympiad/README.md) before increasing the budget.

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

Open `.melvyn/runs/ID/report/index.md` for outcomes, `summary.json` for per-call accounting and `evidence.json` for checkpointed drafts and objections. The SQLite journal references immutable objects by SHA-256. The original time limit continues through interruptions. Standard research allows two simultaneous calls and 90 minutes, reserving the final 15 minutes for review. Quick research has 20 minutes with five reserved. Council and full research requests allow up to 24,576 output tokens, quick research 8,192. Hidden reasoning can exhaust any allowance. Missing usage and prices remain unknown.

Use `melvyna report ID` to verify and export locally. Use `melvyna resume ID --live` after an interrupted run if quota remains. Completed calls replay only against identical packets. A pending dispatch remains charged against the limit and requires reconciliation. Two consecutive transport or gateway failures pause that model for 60 seconds. A provider wait hint or an explicit upstream outage can pause it on the first failure. Other models continue. Ordinary jobs can wait up to five minutes for a fresh assignment. After the bounded specialist wait, the council skips paused seats. A single completed review can identify a repair, but only two fresh passes on identical bytes can approve the revision. When a full research draft fails, the referees can critique surviving notes as partial work.

By default, transport failures do not trigger a new generation. An explicit `--http-retry-budget N` permits at most N separately journaled extra attempts for definite worker HTTP 502, 503 or 504 responses, respecting `Retry-After`. Without a hint the delay doubles from 60 seconds to a maximum of five minutes. The scheduler skips a retry if the requested wait exceeds five minutes or would consume reserved review time. It never retries a Professor call, timeout, connection loss, malformed response or possibly billed unknown outcome. Retry calls count toward the same call and time limits. Resume replays an already recorded retry without sending it again. Resume does not reopen terminal jobs. A different catalog or prompt version requires a fresh experiment. Each new run creates its own budget. Count earlier runs against any shared authorization.

## First Proof replay

### Seven-hour public campaign

**Full research mode submits at most one complete, double-reviewed candidate per problem.** From the repository root in PowerShell, preview the sources, model catalogs and Ultramath availability without generating text.

```powershell
.\firstproof-seven-hours.cmd --full --fetch
.\.venv\Scripts\melvyna.exe platform --usage
```

The maximum live command authorizes up to **$365.04 in OpenAI reservations** across 30 questions. Set `--usd` to a lower positive amount for a smaller campaign-wide cap. The host reserves at most $12.168 for each qualifying continuation and stops allocating once the campaign cap is used; at a $30 cap, at most two complete continuations can be funded at the configured ceilings. Unused allowance may remain. Verify the configured input/output ceilings against your account before launch. With 96,000 input units, the ceilings of $4/$15 per million for Sol and $16/$60 for Astra reserve $0.984 per Sol call and $9.216 per Professor call. Open Math OS usage is separate. A fresh private project in Costa Rica is requested for each native synthesis. Actual member usage and pricing can be unknown.

```powershell
.\firstproof-seven-hours.cmd --full --allow-openai --usd 365.04 --live
```

For a $30 campaign-wide OpenAI cap, use:

```powershell
.\firstproof-seven-hours.cmd --full --allow-openai --usd 30 --live
```

Add `--sample-size 10` to draw ten distinct questions across the three batches. The runner prints and saves the draw order and seed. Supply `--seed NUMBER` to reproduce a preview on launch. Sampled campaigns divide that order among the three queues. Resume with the original spending flags and campaign ID. The saved sample is reused automatically.

Keep the terminal open and prevent sleep. Copy the printed campaign ID. Monitor, resume after interruption, or grade offline with the corresponding command.

```powershell
.\firstproof-seven-hours.cmd --resume ID
.\firstproof-seven-hours.cmd --resume ID --full --allow-openai --usd 365.04 --live
# For a campaign started with a $30 cap, resume with the same cap:
.\firstproof-seven-hours.cmd --resume ID --full --allow-openai --usd 30 --live
.\firstproof-seven-hours.cmd --resume ID --grades .\scores.json
```

Each of three concurrent queues runs ten problems in order. The [Batch 1 TeX](https://github.com/1stproof/batch-1/blob/11a4d2cbe41d9ca1a21ec7b99b025a529d206ea4/First_Proof.tex) importer isolates the question list and macro declarations, retaining the nested conditions in Problem 9. [Batch 2](https://github.com/1stproof/batch-2/blob/274625a22e4748d5f9264ba3614353461520bd20/batch-2-raw-outputs/Batch2Problems/problems.json) uses the ten statement fields. Batch 3 uses the existing corrected Problem 10 and wrapper cleanup. Public solutions exist and earlier pilots overlap, especially Batch 3 Problems 5 and 8. No novelty or unseen-test claim follows.

**How the teams collaborate**

1. Two teams of 16 specialists attack opposite directions. Each Kimi postdoc receives both teams' claim cards. Each team then builds and tests the postdoc's strongest step. DeepSeek works on both sides because it also coordinates native synthesis. Inkling and GLM remain available for blind review.
2. The host combines the evidence in one problem journal with separate space for each team. Ultramath receives the combined packet in a fresh project. Kimi attacks the same obstacle and can identify a precise hard blocker. Missing native work is recorded. A start notification does not qualify as a synthesis.
3. The research workflow uses those findings to develop and challenge one argument. Two distinct failed methods, a countertest, no available routine fix and a confirmed Kimi obstruction are required for paid escalation. Sol develops and strengthens the argument. Kimi rechecks it before the fixed Professor can enter. Professor assignments return to workers for reconstruction and attack, then to Kimi and Sol for integration when time permits. Sol and Professor calls are conditional.
4. The author must solve the entire question. Both blind referees check the exact same manuscript against the original statement. A gap, uncertainty or partial draft can trigger up to two rewrites within the deadline. Each changed version needs two fresh passes. The grading folder accepts only a complete proof or disproof that clears both reviews. Human grading determines correctness.

Open `results.md` in the campaign directory for the candidate list and full question count. Partial work stays in private journals. An unsuccessful mathematical attempt counts as a zero-scored blank. Interrupted review or missing work is tracked separately as blocked. If the paid reserve is unavailable, the workers continue without escalation. The historical `--direct` comparison retains its original submission rules. Start a fresh campaign for the new protocol.

Seven hours is a ceiling. Each question has up to 41 minutes, with up to 17 minutes 30 seconds for initial exploration. The remaining time covers synthesis, research and a protected three minutes for drafting and five for review. Finishing early ends the run. An interrupted mixed stage is quarantined without automatic replay. Check campaign state for skipped or uncertain work. Status reports completed journal usage separately from the native Platform records. Use only campaign resume.

The default is collaborative research. The older direct comparison requires `--direct` and no OpenAI flags. It runs two independent controls and two isolated panels per problem. Use this mode only for a separate comparison.

Under `.melvyn/firstproof/ID/`, keep `plans.json` and `state.json` private. Give graders only `blind/` after completion. Copy its generated template to `scores.json`. For each opaque ID enter at least two independent human C/E/A scores per the [evaluation protocol](evaluation.md), or leave an empty array for missing grades. The grading command checks file hashes and reports each arm separately. Review votes are operational checks only. Missing manuscripts remain blocked.

To repeat the scripted rehearsal after fetching inputs, set `$env:FIRSTPROOF_REHEARSE='1'` and run `.\.venv\Scripts\python.exe -m pytest -q tests/test_full_replay.py`. It uses temporary journals and no inference.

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

Ordinary runs are Open Math OS only. Professor calls have no client or scheduler timeout once dispatched. The host checks budget and time before dispatch. An outstanding call can outlast the review reserve. Reconcile it before considering any separately authorized retry. Mixed research requires all of `--blocker FILE`, `--allow-openai`, a positive `--usd` cap and `--price-ceiling INPUT OUTPUT` in conservative USD per million tokens. The blocker JSON follows [Blocker](../src/melvyna/domain.py). The operator attests to mathematical necessity and independent diagnosis. The host checks two distinct failed methods, a countertest, no routine prerequisites, no ready alternative, remaining time and budget. A local reservation keyed by the exact problem digest rejects duplicate consultations across runs. Resuming a mixed run also requires explicit OpenAI permission.

Use `--blocker FILE` alone with `run research` for a worker-only mathematical intervention. Kimi K3.1 Pro tries to resolve the gap and supplies its argument to the author. A qualifying BLOCKED response is necessary for escalation. Feedback-only and ordinary single consultations receive the curated blocker alone. Multiwave, Sol-assisted and council continuations in research mode also send selected mathematical findings to the Professor from the first wave. Later waves include the narrowed question, latest complete findings and recent task history. Earlier rounds can be omitted to fit. Kimi never grades its own work.

The Professor defaults to the [128,000-token maximum](https://developers.openai.com/api/docs/models/gpt-6.3-astra) from the first wave. An explicit lower ceiling still doubles on subsequent authorized waves up to that maximum. The runner requests [streamed Responses](https://developers.openai.com/api/docs/guides/streaming-responses) with storage disabled. Interrupted output is saved separately from usable feedback. Only provider-reported usage counts as known. Hidden reasoning and unsent text cannot be recovered from a gateway failure.

After an exhausted allowance or timeout, the students attack a narrower subproblem and Kimi checks the result. See `recovery-N.json` for the revised question and findings. A confirmed exhaustion may lead to another authorized wave after reassessment. A timeout, broken connection or HTTP 524 stops paid dispatches and retains the reservation for reconciliation. No empty task list is sent as feedback.

For an explicitly authorized $12 single consultation, `--usd 12 --price-ceiling 10 50 --professor-output 128000` reserves $6.72 at those conservative ceilings. This setting leaves worker limits unchanged and includes reasoning tokens. It cannot raise the provider's account quota. Explicit token ceilings that exceed the authorized budget fail before dispatch.

An explicitly approved calibration can set `--professor-waves 4 --professor-output 16384`. Each Professor call uses maximum reasoning and doubles `max_output_tokens`, with ceilings 16,384, 32,768, 65,536 and the API maximum of 128,000. This is the combined reasoning plus visible-output ceiling; the API has no separate reasoning-token budget. Each Professor response must provide a JSON task list for two author-family calls at the frozen effort. Kimi then rechecks the obstruction before the next Professor round. All Professor reservations are calculated before dispatch and share one exact-problem lock and the aggregate USD cap. At input/output ceilings of 10/50 USD per million tokens and 32,000 input tokens per call, the four reservations total $13.4144. For example, `--allow-openai --usd 15 --price-ceiling 10 50 --professor-output 16384 --professor-waves 4 --http-retry-budget 3` allows four Professor rounds, but only after a fresh qualifying blocker and Kimi's initial BLOCKED diagnosis.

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

Run `.\erdos-six-hours.cmd` from this checkout for a credential-free preview. Add `--live` only after checking the account's rates and Open Math OS quota. This is a native Python process that can run without Codex. Leave the terminal running. The equivalent command is

```powershell
.\.venv\Scripts\melvyna.exe autonomous --erdos-200 --continuous --hours 6 --students 1200 --postdocs 60 --parallel 24 --blocker examples/erdos200/weighted.json --allow-openai --usd 50 --professor-usd 38 --sol-usd 12 --price-ceiling 16 60 --sol-price-ceiling 4 15 --professor-waves 4 --live
```

The rates are example ceilings in USD per million input and output tokens. The runner reserves 96,000 input units for each paid request and up to 128,000 Astra or 40,000 Sol output tokens. At these rates a Professor slot reserves $9.216 and a Sol slot $0.984. Four full exchanges with three Sol calls each reserve $48.672. Six would need $73.008. The preview reports how many full waves fit and rejects a plan that cannot fund even one. Sol and Professor reservations stay in separate allocations. A failed development can consume Sol funds and reduce the remaining number of complete exchanges. Unused estimates never replenish the cap. Open Math OS quota is separate. Wall time, discovery, rate limits, incomplete dossiers and mathematical gates all affect actual capacity.

A rotation comprises 30 pairs. Each side has 16 specialists, one Kimi postdoc and two follow-ups. Both sides feed one shared attempt. At most 11 more calls cover the author, two attempts at the remaining gap, two rewrites and six blind reviews. This gives at most 49 calls per pair and 1,470 per rotation before exchanges. The student count sizes the pairs. The deadline can span multiple rotations. Choose even populations with 2–100 postdocs, 20–200 students per postdoc on average, at most 3,000 students and parallelism 1–64. Actual concurrency grows or falls with measured completions, latency and provider errors. GLM has one review lane. During a long paid dispatch with at least four configured slots, further worker pairs can use all but two slots. They feed the graph and do not initiate paid calls. The next exchange waits for the foreground work and any current pair. A deadline, candidate for human review or five foreground councils without new contributions can end the campaign.

### Completion and shared evidence

Each pair gets the exact target, an obligation with a source locator and acceptance test, and a hashed common packet. The [target reduction](erdos-200-target.md) puts elementary boundary and density arguments into the common packet. The queue attacks finite-region exclusion, pointwise hits and constructions of genuine prime progressions. Odd-indexed pairs prioritize outstanding Professor tasks. Weighted group labels describe the teams. The obligation queue determines the actual mathematical focus.

The campaign writes `obligations.json` beside `mathematics.md`. Follow each source run to the `card/` checkpoints for original receipt hashes and half-open Unicode character offsets. A new derivation hash is a scheduling signal only. Two consecutive visits without one retire the item in this campaign. Rephrasing can still fool this heuristic. The shared packet carries both sides' latest gaps and a bounded selection of prior evidence. The full responses stay in the local journal.

Council admission requires 1,890 seconds. The host protects 480 seconds for integration, 300 for drafting, 900 for review and 30 for export, with at least 180 left for exploration. Local cutoffs after dispatch retain unknown billing. This cannot guarantee provider completion.

Add `--ultramath-synthesis` to the six-hour command to allow one extra private Platform project and one direct reconstruction after a productive foreground pair with over 2,600 seconds left. Platform usage is outside the OpenAI ceiling. The synthesis is optional and its pending marker prevents automatic replay. Both outputs must complete and fit before reuse as unverified leads when revisiting the same obligation. The native lane does not grade manuscripts.

### Public replay and native diagnostics

After `melvyna bench fetch`, run these independently. Omitting `--live` still discovers models for the pilot. The synthesis preview only reads its source journal.

```powershell
python -m melvyna.pilot samples --live
python -m melvyna.pilot paired --live
python -m melvyna.pilot native --live
python -m melvyna.synthesis PAIRED_RUN_ID --live
```

The public pilot uses the full Batch 3 hyperfield statement. The direct control draws two independent samples per author. The paired run caps at 18 calls. The native arm creates a fresh private project in Costa Rica and four chats, requests DeepSeek at max with the same member guidance and stops unfinished work after about seven minutes. Chats share a project, so complete isolation is unverified. Synthesis uses one separate project at high effort for up to four minutes and sends the same bounded card packet to a fresh Inkling context. Inspect `.melvyn/native/TRIAL/` for inputs, catalog, session history, coordinator usage and stop evidence. A stop request alone cannot establish termination. Never automatically repeat an uncertain dispatch.

### Inspect and recover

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

See the [weighted-conductor program](erdos-200-weighted-program.md) for the exact unverified reduction, pinned Professor derivation, associated assignments, Sol audit and open tests. New continuous campaigns seed a local graph from curated results, the verified historical journal where available and finished sibling graphs. Each node has provenance, premises and a status. Corrections and refutations invalidate recorded dependents. Unreported mathematical dependencies cannot be inferred reliably. The legacy archive of excerpts remains available for older workflows. Each continuous council freezes a common corpus and one obligation for both teams. The two teams use the same author family within a pair, rotating together across cycles. Both postdocs see both sides' findings. Exchanges receive the shared evidence and current obligation. Blind reviewers receive the target and anonymous candidate alone. Two independent passing reports record a review milestone only. They cannot establish truth, originality or a Lean build.

The group labels use initial weights of 40% development, 20% open obligations, 15% verification, 15% alternatives and 10% computation. Distinct reviewed results increase a group's share. Stalled groups rest for ten pair indices. A Professor assignment receives a stable ID, constructive and adversarial teams, Kimi oversight and a record of attempts. A reported resolution requires further review. A changed Kimi gap, new student evidence and a fresh confirmed hard mathematical diagnosis can qualify a subsequent exchange. Model IDs, panel numbers and run IDs alone cannot unlock repeated spending. Similarity is heuristic. Ambiguous requests never receive automatic paid retries.

Worker preflight measures serialized UTF-8 bytes against discovered windows with output and framing reserves. Paid discovery verifies pinned IDs and records any reported window. Missing paid context metadata leaves the conservative authorization ceiling in force. Byte accounting is exact for the serialized body and conservative for token counts. Complete arguments stay local. The handoff can drop uncited background cards and split explicitly labeled self-contained lemmas with a lossless reconstruction check. Mathematical independence still needs review. An indivisible argument beyond the available ceiling is recorded for decomposition. Historical campaigns retain their existing workflow on resume.
