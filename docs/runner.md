# Running melvynA

Use the [quick start](../README.md) from the repository root. All examples below assume the virtual environment is active. Alternatively prefix each command with `uv run --locked`. The CLI writes UTF-8 artifacts to `.melvyn/`. They include the supplied text, drafts and worker replies. Treat this directory as private research data.

## One standalone question

From the checkout, write a self-contained UTF-8 prompt. Give the exact definitions, the quantifiers and the single implication you need. Each command below works separately. The first previews offline, the second checks only Astra's catalog entry, and the third sends one paid request.

```powershell
.\.venv\Scripts\melvyna.exe ask prompt.md
.\.venv\Scripts\melvyna.exe ask prompt.md --discover
.\.venv\Scripts\melvyna.exe ask prompt.md --live
```

On Windows, `.\ask.cmd prompt.md --live` is a shortcut with paths relative to this checkout. For a short prompt use `melvyna ask --text "Prove or refute ..."`. A file preserves TeX and avoids shell history. The filename `-` reads UTF-8 from stdin. No council, diagnosis, prior messages, extra instructions, tools or automatic follow-up are attached. The answer goes to stdout and `.melvyn/runs/ID/report/answer.md`. The run ID and cost preview go to stderr. Use `melvyna report ID` for a local re-export.

| Selection | Work | Default maximum output including reasoning |
| --- | --- | ---: |
| `--model astra` (default) | GPT-6.3 Astra max solves one mathematical blocker | 128,000 |
| `--model sol` | GPT-6.2 Sol xhigh independently solves, extends or repairs an argument | 40,000 |
| `--model deepseek` | DeepSeek V4.1 Flash high explores branches, checks examples and examines supplied references | 16,384 |

Use the relevant [local credential](open-math-os.md#credentials) only. The OpenAI models use streamed Responses with storage disabled. DeepSeek uses the project Chat Completions API. The operator picks each question and checks any suggested code or sources separately. A text response cannot establish that a computation ran or a source was retrieved.

The default OpenAI limit is $10 **per invocation**. The runner reserves at the project's assumed ceilings of $16/$60 per million input/output tokens for Astra and $4/$15 for Sol. It counts serialized request bytes plus 128 as input units, up to 144,000. Check account pricing before spending. These are local reservations, not provider billing guarantees. Lower the output ceiling with `--max-output-tokens` and the reservation limit with `--usd`. Project quota is separate. A paid prompt already reserved for that model points back to its original run. An interruption leaves the reservation in place. Never retry an unknown payment.

For the [residue question on the sieve cutoff](../examples/erdos200/polynomial-cutoff.md), add `--erdos-200` to opt into future campaign use. Only a complete reply from the requested model is eligible. A new theory graph checks the prompt and receipt against the original journal, imports the complete argument as a proposal and keeps any explicit gap and next test. Compact briefs may omit a large proposal. This option leaves existing graphs and reviewer decisions untouched. Leave it off for unrelated or private prompts.

## Solve a question

The rest of this reference covers earlier group workflows with different rosters. For an operator-directed proof attempt use [one standalone question](#one-standalone-question).

Run `melvyna solve question.md` to discover the catalog and preview seats and limits. Append `--live` to submit to the project. DeepSeek writes by default. Use `--author inkling` to swap the writing and reconstructing families. GLM 5.4 is the second, adversarial referee.

| Command | Mathematical work | Maximum requests |
| --- | --- | ---: |
| `solve FILE` | Independent construction and attempted refutation, one author, up to two repairs and three blind pairs | 13 |
| `solve FILE --team` | Also test compatibility and seek a countermodel using both initial arguments | 15 |
| Either with `--blocker gap.json` | Kimi at high effort attempts the exact obstruction after seeing both routes | 14 or 16 |

Choose a single statement, include the conventions that affect its truth and give the actual acceptance criterion. Workers choose the method. A working note has a best result, derivation, gap and next test. A fresh worker attacks the gap. For a complete draft, both reviewers receive identical text with the question. A substantive objection goes back for calculation and repair. A missing or ambiguous vote alone stops the review without approval. See [the comparison](harness-audit.md) before choosing a larger team.

Open `.melvyn/runs/ID/report/index.md`. Read the actual proof or strongest partial result and its first missing step. The full private journal keeps prior attempts. [Operator instructions](operations.md) cover native leads, and the [extended reference](protocols.md) covers councils, tools, historical First Proof campaigns and older multiwave workflows.

## Exceptional consultation

A standalone `solve` can consult Astra once. Start with a [specific mathematical question](../examples/erdos200/screened-starts.md) and a [matching blocker](../examples/erdos200/screened-starts.json). Include two failed methods, a real countertest and an independent diagnosis. The example below is a preview with illustrative ceilings per million input and output tokens. It requires both catalogs. Never add `--live` without separate authorization for the spend and the submitted material.

```sh
melvyna solve question.md --blocker gap.json --allow-openai --usd 20 --price-ceiling 16 60 --sol-price-ceiling 4 15
```

The two project workers get the obstruction directly. Kimi must try the step and confirm a hard mathematical blockage. The host checks the two distinct responses, actual models, source question, blocker and Kimi's decision against the exact briefing. A different text alone cannot establish distinct mathematics. No timer, vote or unresolved task count unlocks spending.

The optional Astra max response gets two independent mathematical tests. If configured, Sol xhigh gets one development call after successful tests. The author integrates the work. The same blind gate remains. Omit the Sol rates for Astra alone. Use this path without `--team`. At the example ceilings the 96,000-byte input allowance reserves $9.216 for Astra and $0.984 for Sol. No second wave or automated paid retry is available. A reservation on the same problem can prevent duplicate dispatch. Inspect [provider boundaries](open-math-os.md) and [extended consultation rules](protocols.md#exceptional-consultation).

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

## Read, resume and assess

Use `melvyna history --impact RUN` for a single verified journal, or omit the ID for the complete local snapshot. It distinguishes supplied proofs, claimed completions, explicit partials and scoped lemmas. Counts include missing calls. Objection fractions use usable reports. The summary contains no draft text.

Run `melvyna history` offline for aggregate assignments, failures, missing results, campaign states and native activity. Use `melvyna recheck ID --slot opening --export` on a Professor-first **child journal** to reconstruct an old review pair without dispatching or altering the original decision. Other slots are `draft-0`, `draft-1` and `draft-2`. Inspect the exact packet, individual obligations and reports under `.melvyn/rechecks/ID/SLOT/`. The command requires both original receipts. It accepts one JSON value, optionally in a single Markdown code fence. Duplicated keys, extra prose, changed packets and incomplete reports fail the check.

Open `.melvyn/runs/ID/report/index.md` for outcomes, `summary.json` for per-call accounting and `evidence.json` for checkpointed drafts and objections. The SQLite journal references immutable objects by SHA-256. The original time limit continues through interruptions. Standard research allows two simultaneous calls and 90 minutes, reserving the final 15 minutes for review. Quick research has 20 minutes with five reserved. Research, council and campaign requests now ask for up to 128,000 output tokens per call, subject to model context and provider limits. Hidden reasoning can consume output allowance. Missing usage and prices remain unknown.

Use `melvyna report ID` to verify and export locally. Use `melvyna resume ID --live` after an interrupted run if quota remains. Completed calls replay only against identical packets. A pending dispatch remains charged against the limit and requires reconciliation. Two consecutive transport or gateway failures pause that model for 60 seconds. A provider wait hint or an explicit upstream outage can pause it on the first failure. Other models continue. Ordinary jobs can wait up to five minutes for a fresh assignment. After the bounded specialist wait, the council skips paused seats. A single completed review can identify a repair, but only two fresh passes on identical bytes can approve the revision. When a full research draft fails, the referees can critique surviving notes as partial work.

By default, transport failures do not trigger a new generation. An explicit `--http-retry-budget N` permits at most N separately journaled extra attempts for definite worker HTTP 502, 503 or 504 responses, respecting `Retry-After`. Without a hint the delay doubles from 60 seconds to a maximum of five minutes. The scheduler skips a retry if the requested wait exceeds five minutes or would consume reserved review time. It never retries a Professor call, timeout, connection loss, malformed response or possibly billed unknown outcome. Retry calls count toward the same call and time limits. Resume replays an already recorded retry without sending it again. Resume does not reopen terminal jobs. A different catalog or prompt version requires a fresh experiment. Each new run creates its own budget. Count earlier runs against any shared authorization.

## Five-priority campaign

The Windows launcher runs `melvyna erdos-five` from the checkout. Preview offline,
check the two paid model IDs without inference, then authorize the entire loop
with the last command. It uses only the [local OpenAI key](open-math-os.md#credentials).

```powershell
.\erdos-continuous.cmd
.\erdos-continuous.cmd --discover
.\erdos-continuous.cmd --live
```

**One allocation of $200.** The parent ID is printed before generation and
saved in `.melvyn/erdos-five/parent.json`. Running the live launcher twice
cannot create a second allocation. The cap belongs to this new campaign.
Earlier reservations, votes and outstanding charges stay in their original
journals. The standalone `ask --live` permission still covers exactly one call.

1. The runner freezes the five private UTF-8 files `P21.md`, `P23.md`, `P11.md`,
   `P15.md` and `P20.md` from `.melvyn/blind/`. These private inputs must be
   present locally. Five concurrent, stateless GPT-6.3 Astra max requests each
   receive one complete file as input and the same research instructions. No
   solver sees another attempt, the synthesis, grader material or the host review.
2. Sol waits for all five calls to finish and all five answers to pass
   transport and receipt checks. One failed or incomplete answer blocks
   synthesis. The other streams finish and their replies are saved.
   GPT-6.2 Sol xhigh receives all five questions and complete arguments, the
   exact original problem, the [host's mathematical review](erdos-200-five-review.md)
   and prior final assessments as space allows. It must
   reconstruct the best argument, compare contributions and overlaps, give
   the precise gap, choose one lead and write a new test and acceptance
   criterion for each file. Each next prompt keeps its original statement,
   followed by just its own mathematical brief, test and criterion.
3. A low or stuck assessment, no distinct proposed mathematical gain, identical
   attempts, or a repeated test triggers one Astra max steering call with
   required [web search](https://developers.openai.com/api/docs/guides/tools-web-search).
   It receives the questions and assessment and is instructed to search public
   mathematical terms only. The runner records search actions and returned
   source URLs. A second Sol xhigh synthesis gets the full attempts, initial
   assessment, steering argument and search provenance. Its priorities replace
   the provisional set. Tests still repeating earlier work stop the run.
   Similarity checks are routing aids. Source applicability and novelty need inspection.
4. The next five run from the saved revision. No wall-clock limit applies.
   A claimed root solution stops as a **candidate**. The anonymous manuscript
   and original question in `report/blind/` need two independent, eligible
   readers on identical bytes. No author can certify its own work. Scoped
   claims, other manuscripts, literature leads and Sol assessments remain proposals.

### Funding and recovery

The runner requests the standard service tier. It assumes [long-context
ceilings](https://developers.openai.com/api/docs/pricing) of $16/$60 per
million input/output tokens for Astra and $4/$15 for Sol.
[Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and
[Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) each allow
922,000 input tokens and 128,000 output tokens including reasoning. A smaller
catalog window takes precedence. A wave holds room for all five attempts and
up to $5.608 for the full Sol input and a 128,000-token Sol response.
If needed the final wave reduces all five Astra output ceilings together from
128,000 in steps of 1,000 down to 64,000. Effort stays at max. A smaller
remaining balance stops the campaign. No partial wave is purchased.

Before a wave the runner checks that Sol has room for all five maximum
answers. It checks again with the complete replies before synthesis, and
protects space for the steering argument before buying the search. The first
size estimate counts serialized UTF-8 bytes plus 128. During a live run,
when that estimate is too large, the runner submits the same input fields
to the [input token counter](https://developers.openai.com/api/docs/guides/token-counting).
This generates no answer. Counts are saved by request digest. A large request
admitted this way reserves up to the whole input window. If necessary Sol
drops the oldest whole prior assessments from its input, keeping them in the
journal and recording the omission. All five current proofs must still fit
in full. The campaign has no local deadline on discovery, counting, inference
or the wait for the final stream. A stalled connection can wait indefinitely.
Provider and network interruptions remain possible.

One steering call reserves the published [Astra input limit](https://developers.openai.com/api/docs/models/gpt-6.3-astra)
of 922,000 units to allow for retrieved text, 128,000 output tokens and up to
five $0.01 web calls. Including the Sol replan, up to $28.09 must be available.
If it is unavailable the provisional files remain on disk and the campaign stops.
Unused reservations never recycle. These are local spending limits. Account
premiums, actual charges, provider rate limits and provider availability are
separate. A run can finish with funds unallocated.

Press Ctrl+C once to pause after in-flight calls. A forced exit may leave
unknown charges. For status, local report regeneration and live continuation
respectively, replace `ID` with the printed parent.

```powershell
.\.venv\Scripts\melvyna.exe status ID
.\.venv\Scripts\melvyna.exe report ID
.\erdos-continuous.cmd --resume ID --live
```

The parent verifies its manifest, catalog, reservations and request fingerprints
before continuing. A failed, incomplete, wrong-model, pending or uncertain
dispatch cannot be retried. Inspect the saved evidence and check the provider
account before any separate recovery decision. Missing usage keeps the full
reservation. Malformed Sol output, a missing search receipt and an oversized
handoff stop further dispatch. No answer is silently shortened.

Open `.melvyn/runs/ID/report/index.md` for the lead, gap and stage history.
The same folder contains `current/` with the latest five files, each round's
questions and answers, `synthesis.md`, any steering and replan, and the next
agenda. `theory.md`, `progress.json`, `summary.json` and the parent's
`theory.db` preserve the mathematics, comparisons and costs. These are
regenerable exports. Replay reads the immutable journal, so editing an
export cannot change future assignments. The original private prompts stay intact.

## Professor-first Erdős 200

Historical Professor-first runs use Kimi, Inkling and GLM. They retain
the earlier $100 preset and cannot be resumed through the five-priority launcher.
Only for a separately authorized historical continuation use

```powershell
.\.venv\Scripts\melvyna.exe autonomous --resume CAMPAIGN --allow-openai --live
```

The opening reserves $8.192 for 32,000 input units and up to 128,000 output tokens. New continuous runs freeze the [scope audit](erdos-200-campaign-audit.md), source summaries, exact endpoint counts, a public arXiv metadata refresh and local graph evidence before inference. The search sends a fixed public query only. Abstracts are unverified leads. A search failure leaves the curated brief available. Inspect `research-memory.json` and `opening-research.json` under the campaign ID. An oversized refresh is omitted from the opening first. First Proof stays closed-book.

The first inference sends the exact question and brief to GPT-6.3 Astra
at max. New expert-led openings include the [rare-start bound](erdos-200-sparse-hits.md)
and [two-sum test](erdos-200-two-sums.md), the [reviewed discrete grid bound and open arithmetic step](erdos-200-screened-starts.md), and the latest verified Sol
advice when it fits. These are research leads. The opening cannot qualify
a later consultation. Two blind referees check a complete proposal. An
interrupted opening retains its reservation and cannot be repurchased on resume.

The historical **$100** preset used 20 Kimi panels in a rotation, up to four requests in flight, eight conditional exchanges and no routine Sol supervision. At the illustrated [price ceilings](https://developers.openai.com/api/docs/pricing), each exchange reserves at most $9.984 for Astra and $1.176 for Sol, including 144,000 input bytes per request. The opening and eight full exchanges reserve $97.472. The actual window can be smaller. Oversized packets remain recoverable. No budget increase or truncation happens automatically. Verify current rates before any launch. Project quota is separate.

### Expert-led councils

New campaigns first test a usable opening. They then keep one eligible assignment active until it passes scoped review, is refuted, becomes stale or reaches two distinct attempts. A capped assignment remains mathematically open. A concrete new test is required to reactivate it. The source statement, acceptance and parent stay fixed. Eligible work from a paused exchange can enter the new graph as an unverified proposal after its receipts and briefing are checked. Its consultation authority never carries over.

The [three-hour audit](erdos-200-three-hour-audit.md) explains this new
protocol. It applies only to a funded, focused continuous campaign with
`--expert-led`. A resume keeps its frozen policy and budget.

1. Check the pinned Kimi model supports high effort. Two independent Kimi
   attempts tackle the same obligation in parallel when capacity allows.
   The rotating author family builds on one attempt and tests the other.
   One joint draft combines the four contributions. A repeat can stop at
   five calls. A well-formed open result with a genuine tested obstruction
   moves to fresh assessment after any scoped review. The usual full
   revision and two-review requirements still apply to complete candidates.
   A council has at most 15 calls. No background pair runs during an exchange.
2. Nominate a distinct question backed by a Kimi derivation and the actual
   same-side response that tested it. Check both teams for an eligible gap.
   A final permitted visit can still nominate its tested open result when
   every response and the required coverage are present. This grants no
   additional council visit. Original claims, roles, requests and receipts
   are checked again at the paid boundary.
3. A fresh Kimi high attempt must confirm the hard mathematical blocker,
   including any inherited task coverage. With available budget the next
   request is Astra max. A routine gap, available alternative, repeat,
   missing evidence, changed question or incomplete coverage prevents
   escalation. No elapsed-time trigger authorizes a call. A delivered Astra
   proposal gets two local tests, up to one Sol xhigh development when
   configured, and another Kimi attempt. Its eligible tasks get first
   consideration in the next pair. A partial manuscript with all tasks
   covered returns to the task queue without further routine rewrites.

There is no campaign deadline or local inference timeout in this historical preset. An explicit `--request-seconds` with `--until-stopped` sets a per-call limit. A timeout after dispatch can leave an unknown charge. Provider limits, a reviewed root candidate, five foreground councils without new contributions, exhausted obligations or unavailable providers can still stop work. Ctrl+C pauses the campaign. Resume the parent only. Worker research can continue after the historical OpenAI allocation is spent.

## Inspect and recover

For a paused continuous campaign, run `melvyna campaign-index CAMPAIGN`
offline. It verifies the saved manifest, request fingerprints, receipts and
checkpoint objects with read-only SQLite connections. The private
`.melvyn/audits/CAMPAIGN/report.md` and `index.json` preserve the original task
snapshot alongside the journal projection. A review is indexed under the
manuscript bytes actually dispatched. A received verdict can differ from the
strict parser's decision. A dispatch without a terminal checkpoint stays
uncheckpointed. No command here authorizes a retry or a billing adjustment.

### Status and reconciliation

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
