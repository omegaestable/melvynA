# Running melvynA

Use the [quick start](../README.md) from the repository root. All examples below assume the virtual environment is active. Alternatively prefix each command with `uv run --locked`. The CLI writes UTF-8 artifacts to `.melvyn/`. They include the supplied text, drafts and worker replies. Treat this directory as private research data.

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
| `run research` | Two initial routes, a draft, two blind reviews, at most one repair with two fresh reviews, and an explanation. Nine calls maximum. Add one for literature when sources or a query are supplied, one for a hard blocker with Kimi, up to four per authorized Professor wave and any explicit HTTP retry allowance. |

Commands under `run` require `--problem FILE --live`. Use small UTF-8 inputs and repeat `--source FILE` for exact supporting material. The CLI sends those texts to the selected project models. Check permission to disclose them first. Do not include identifying information in a manuscript intended for blind review. Anonymization removes routing metadata. It cannot recognize every self-identification in prose.

Inkling is the default author. Select `--author deepseek` to rotate the writing role. The other family reconstructs the proof and GLM 5.3 tries to refute it. A standalone audit defaults to DeepSeek and Inkling. Declare prior contributors with `--author-family` using each provider ID prefix. The planner excludes those families before any generation. Repeat `--referee` to request eligible reviewers. The planner always requires two independent families and reserves GLM for blind review. The older `three-family` option is a compatibility alias. Use `report` for historical runs.

New research and routine jobs use low reasoning effort when supported by the assigned workers. Select `--effort provider` for provider defaults, or a supported common level such as `--effort high` for a specific investigation. The Professor always uses maximum effort. For a fast, focused lemma, try the first command below.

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

The host keeps full visible responses and passes bounded excerpts to collaborators. It labels truncated text as unfinished. Empty responses, refusals and model mismatches contribute no text. When drafting fails, a panel can send working notes for criticism but cannot promote them. Reports link visible research notes even when no draft survived. A failed OpenAI call is recorded separately so the workers can continue without repeating the consultation.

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

```sh
melvyna bench fetch
melvyna bench plan --three-family --compact --effort low --out .melvyn/compact.json
melvyna bench run --manifest .melvyn/compact.json --live
```

Fetch downloads only pinned public inputs and the baseline prompt. Planning discovers the live catalog and freezes the seed, case order, roles, exact questions, effort, concurrency and caps. Execution recomputes the manifest before dispatch. Version 6 requires GLM and the other author family for each draft. The standard profile allows 36 calls. The compact profile allows 24 calls and 60 minutes with no revisions. These are limits per block. Count previous runs against a shared authorization. The [protocol](evaluation.md) defines all arms and grading scales.

New benchmark plans default to low effort and `--parallel 4`. Up to eight concurrent requests are configurable. Values of one or two preserve serial arm order, with paired calls limited by that setting. Higher values overlap independent arms within one shared semaphore and SQLite reservation limit. Use `--parallel 2 --effort provider` to match the initial concurrency and reasoning settings. For the three-request scoped diagnostic, plan with `--suite firstproof-quotient --councils R --quick`.

Give graders only the completed `report/blind/` bundle. Copy `grading-template.json` and add an array of independent scores for each anonymous ID, e.g. `[{"C":0.5,"E":1,"A":0}]`. Keep an empty array for missing grades. Run `melvyna bench score ID --grades FILE`. Scores go to `report/human-scores.json`. Provider failures remain separate from mathematical blanks. Any identity embedded by a model needs review before sharing.

## Exceptional consultation

Ordinary runs are Open Math OS only. Professor calls have no client or scheduler timeout once dispatched. The host checks budget and time before dispatch. An outstanding call can outlast the review reserve. Reconcile it before considering any separately authorized retry. Mixed research requires all of `--blocker FILE`, `--allow-openai`, a positive `--usd` cap and `--price-ceiling INPUT OUTPUT` in conservative USD per million tokens. The blocker JSON follows [Blocker](../src/melvyna/domain.py). The operator attests to mathematical necessity and independent diagnosis. The host checks two distinct failed methods, a countertest, no routine prerequisites, no ready alternative, remaining time and budget. A local reservation keyed by the exact problem digest rejects duplicate consultations across runs. Resuming a mixed run also requires explicit OpenAI permission.

Use `--blocker FILE` alone with `run research` for a worker-only mathematical intervention. Kimi K3.1 Pro tries to resolve the gap and supplies its argument to the author. A qualifying BLOCKED response is necessary for escalation. A bypass, uncertainty or failed call keeps the Professor out. OpenAI receives the operator's blocker packet and, in an explicitly authorized multiwave run, bounded summaries of prior task lists and worker findings. The council reconstructs and attacks returned proposals before drafting. Kimi never grades its own work.

For an explicitly authorized $12 single consultation, `--usd 12 --price-ceiling 10 50 --professor-output 128000` reserves $6.72 at those conservative ceilings. This setting leaves worker limits unchanged and includes reasoning tokens. It cannot raise the provider's account quota. Explicit token ceilings that exceed the authorized budget fail before dispatch.

An explicitly approved calibration can set `--professor-waves 4 --professor-output 16384`. Each Professor call uses maximum reasoning and doubles `max_output_tokens`, with ceilings 16,384, 32,768, 65,536 and the API maximum of 128,000. This is the combined reasoning plus visible-output ceiling; the API has no separate reasoning-token budget. Each Professor response must provide a JSON task list for two author-family calls at the frozen effort. Kimi then rechecks the obstruction before the next Professor round. All Professor reservations are calculated before dispatch and share one exact-problem lock and the aggregate USD cap. At input/output ceilings of 10/50 USD per million tokens and 32,000 input tokens per call, the four reservations total $13.4144. For example, `--allow-openai --usd 15 --price-ceiling 10 50 --professor-output 16384 --professor-waves 4 --http-retry-budget 3` allows four Professor rounds, but only after a fresh qualifying blocker and Kimi's initial BLOCKED diagnosis.

## Platform access

In Open Math OS use Settings → API keys → Platform API. Save the single `nuc_oc_` key in the ignored `.secrets/platform.txt` or set `OPENMATHOS_PLATFORM_KEY`. This credential acts across teams. Keep it out of chat and separate from project inference.

`melvyna doctor` checks location offline. `melvyna platform --team "TEAM" --project "PROJECT"` checks the named project and reads Ultramath availability using orgs, org_projects and model_catalog. The defaults are Costa Rica and melvynA. That catalog does not predict direct inference uptime. No project file reads, VM wake, chat or model generation occur.
