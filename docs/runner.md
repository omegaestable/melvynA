# Running melvynA

Use the [quick start](../README.md) from the repository root. All examples below assume the virtual environment is active. Alternatively prefix each command with `uv run --locked`. The CLI writes UTF-8 artifacts to `.melvyn/`. They include the supplied text, drafts and worker replies. Treat this directory as private research data.

## Choose the shortest path

| Command | Work and maximum requests |
| --- | --- |
| `doctor --offline`, `demo`, `report ID`, `usage` | Local only. The demo uses four scripted reports. The usage command aggregates live receipts across this checkout, including failures and unfinished calls. It cannot read a team balance. |
| `catalog` | Project Model API discovery. Saves capabilities to `.melvyn/catalog.json`. No generation. |
| `calibrate --live` | One synthetic counterexample check per project worker, at most four. |
| `run audit` | Two blind referees read the same proof. No repair or tie-break. |
| `run literature`, `notation`, `compute`, `explain` | One specialist and one separate checker. The outcome is a proposal. |
| `run formalize` | Two requests. With a trusted header, allow one extra proof-body revision on a failed diagnostic. |
| `run research --quick` | One focused draft by Inkling and two simultaneous independent reviews. Three calls maximum, no Professor, repair or separate exposition. |
| `run research` | Two initial routes, an author, two blind reviews, at most one repair and two new reviews, plus a separate explanatory note. Nine requests maximum. A qualified mixed run adds a current diagnosis, one consultation and two worker checks, for at most 13. |

Commands under `run` require `--problem FILE --live`. Use small UTF-8 inputs and repeat `--source FILE` for exact supporting material. The CLI sends those texts to the selected project models. Check permission to disclose them first. Do not include identifying information in a manuscript intended for blind review. Anonymization removes routing metadata. It cannot recognize every self-identification in prose.

Inkling is the default author. Select `--author glm` to rotate the writing role. The other author family and Muse review the result. For a standalone audit GLM and Inkling review independently. Declare prior contributors with `--author-family` using the provider ID prefix. A contributor cannot review their own proof. The older `three-family` option now aliases the three active families. Historical Kimi runs are read-only.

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

## 100-agent council

Run `melvyna bench fetch` once, then `melvyna council` to inspect the catalog and budget. `melvyna council --live` starts a new 100-request run. Use `melvyna resume ID --live` after interruption. Avoid relaunching a fresh run to inspect progress. Run `melvyna report ID` to rebuild the local panel overview and linked assignment notes.

Use `melvyna council --hyperfield` for a single-problem plan with five matched pairs on Batch 3 Problem 5. Add `--live` only to start a new run. The five focuses cover direct argument, normalization, finite counterexamples, compatible witnesses and structural reduction. Keep this separate from the default two-problem profile.

By default five pairs tackle three graph questions and two hyperfield questions. The analyst and strategist start independently on identical prompts across the paired models. Only these ten pairs support matched comparison. The skeptic and experimentalist see those leads and any earlier handoff from the same author family on that question. The lemma prover and hypothesis auditor get the accumulated notes. Kimi then tackles the obstruction before the author writes. The two referees receive the question and anonymous manuscript alone.

The host keeps full visible responses and passes bounded excerpts to collaborators. It labels truncated text as unfinished. Empty responses, refusals and model mismatches contribute no text. When drafting fails, a panel can send working notes for criticism but cannot promote them. Reports link visible research notes even when no draft survived. A failed OpenAI call is recorded separately so the workers can continue without repeating the consultation.

Run one matched pair of panels at a time. Each family has at most two concurrent calls, Muse one. Two consecutive transport or gateway failures pause a family for 60 seconds before a single probe on a fresh assignment. No automatic retries. A missing referee prevents promotion. The planned split is 40 GLM, 40 Inkling, 10 Kimi and 10 Muse. The four-hour ceiling includes 15 minutes reserved for review. A continuation records its own calls, parent and remaining allowance. The problems are public and the prompts reflect earlier research.

### Compare specialists

Run `melvyna bench rotations --checker glm --seed 20261221` to print a balanced schedule offline. Each row is a round and each column is a case. Keep the source bundle and settings fixed. For example, `melvyna run notation --problem notation.md --worker inkling --checker glm --live` dispatches one pair. This works for all five short specialist tasks. Each live task requires its own quota.

### Literature and notation

`melvyna search "ti:pythagorean" --count 2 --out .melvyn/leads.json` sends that query to the public arXiv API. It looks up metadata only. The path must be new. A model never gets automatic web access. Supply the returned file as a source if appropriate. Check originals and dates separately.

```sh
melvyna run literature --problem examples/squares/problem.md --source examples/squares/source.json --hypothesis "x and y are real" --live
```

The checker matches a cited ID, version, locator and statement against a supplied [transcription](../examples/squares/source.json). Every required hypothesis must appear in the operator's repeatable `--hypothesis` arguments. Text without a versioned transcription remains unverified. A match establishes consistency with the transcription. The reader must still check the original and the application. For notation the host replays each whole-identifier rename in a unique quoted scope, checks reversibility and compares quantifier order. This lexical check cannot establish semantic equivalence.

### Computation, TeX and Lean

The built-in grid check uses exact arithmetic. For generated artifacts the host requires Docker with a preinstalled, trusted image pinned by digest in `MELVYNA_PYTHON_IMAGE`, `MELVYNA_TEX_IMAGE` or `MELVYNA_LEAN_IMAGE`. Use `repository@sha256:<64 lowercase hex digits>`. The entrypoint must be `python`, `pdflatex` or `lean` on the image's PATH. Bundle libraries and the Lean search path into the image. It must support UID 65534 and read-only execution.

`melvyna check lean file.lean` (or `python` or `tex`) uses no network or repository mount. Only the designated input file is mounted, read-only. The runner disables pulls, capabilities, privilege escalation and TeX shell escape. Limits are one CPU, 2 GiB RAM, 32 processes, 64 MiB scratch, 64 KiB combined output and 45 seconds. A missing image or runtime yields `unavailable`. There is no host execution fallback.

Formalization without a header proposes a target for review. With a trusted header, supply imports, optional open statements and a single one-line theorem ending in `:=`. The runner appends the proof body, checks for disallowed constructs and inspects `#print axioms`. This is a diagnostic. A trusted target comparison and independent audit remain necessary before adopting untrusted Lean output.

## Read, resume and assess

Open `.melvyn/runs/ID/report/index.md` for outcomes, `summary.json` for per-call accounting and `evidence.json` for checkpointed drafts and objections. The SQLite journal references immutable objects by SHA-256. The original time limit continues through interruptions. Standard research allows two simultaneous calls and 90 minutes, reserving the final 15 minutes for review. Quick research has 20 minutes with five reserved. Council and full research requests allow up to 24,576 output tokens, quick research 8,192. The Professor ceiling falls to 8,192 when the larger reservation exceeds the authorized cap. The smaller reservation must still pass the price check. Hidden reasoning can exhaust any allowance. Missing usage and prices remain unknown.

Use `melvyna report ID` to verify and export locally. Use `melvyna resume ID --live` after an interrupted run if quota remains. Completed calls replay only against identical packets. A pending dispatch remains charged against the limit and requires reconciliation. No transport failure triggers an automatic new generation. Resume does not reopen terminal jobs. A different catalog or prompt version requires a fresh experiment. Each new run creates its own budget. Count earlier runs against any shared authorization.

## First Proof replay

```sh
melvyna bench fetch
melvyna bench plan --three-family --compact --effort low --out .melvyn/compact.json
melvyna bench run --manifest .melvyn/compact.json --live
```

Fetch downloads only pinned public inputs and the baseline prompt. Planning discovers the live catalog and freezes the seed, case order, roles, exact questions, effort, concurrency and caps. Execution recomputes the manifest before dispatch. The standard profile allows 36 calls. The compact profile allows 24 calls and 60 minutes with no revisions. These are limits per block. Count previous runs against a shared authorization. The [protocol](evaluation.md) defines all arms and grading scales.

New benchmark plans default to low effort and `--parallel 4`. Up to eight concurrent requests are configurable. Values of one or two preserve serial arm order, with paired calls limited by that setting. Higher values overlap independent arms within one shared semaphore and SQLite reservation limit. Use `--parallel 2 --effort provider` to reproduce the initial settings. For the three-request scoped diagnostic, plan with `--suite firstproof-quotient --three-family --councils R --quick`.

Give graders only the completed `report/blind/` bundle. Copy `grading-template.json` and add an array of independent scores for each anonymous ID, e.g. `[{"C":0.5,"E":1,"A":0}]`. Keep an empty array for missing grades. Run `melvyna bench score ID --grades FILE`. Scores go to `report/human-scores.json`. Provider failures remain separate from mathematical blanks. Any identity embedded by a model needs review before sharing.

## Exceptional consultation

Ordinary runs are Open Math OS only. Mixed research requires all of `--blocker FILE`, `--allow-openai`, a positive `--usd` cap and `--price-ceiling INPUT OUTPUT` in conservative USD per million tokens. The blocker JSON follows [Blocker](../src/melvyna/domain.py). The operator attests to mathematical necessity and independent diagnosis. The host checks two distinct failed methods, a countertest, no routine prerequisites, no ready alternative, remaining time and budget. A local reservation keyed by the exact problem digest rejects duplicate consultations across runs. Resuming a mixed run also requires explicit OpenAI permission.

Use `--blocker FILE` alone with `run research` for a worker-only mathematical intervention. Kimi K3.1 Pro tries to resolve the gap and supplies its argument to the author. A qualifying BLOCKED response is necessary for escalation. A bypass, uncertainty or failed call keeps the Professor out. Only the operator's blocker packet goes to OpenAI. The council reconstructs and attacks the returned proposal before drafting. Kimi never grades its own work.

For an explicitly authorized $12 consultation, `--usd 12 --price-ceiling 10 50 --professor-output 128000` reserves $6.72 at those conservative ceilings. This setting leaves worker limits unchanged and includes reasoning tokens. It cannot raise the provider's account quota. Explicit token ceilings that exceed the authorized budget fail before dispatch.

## Platform access

In Open Math OS use Settings → API keys → Platform API. Save the single `nuc_oc_` key in the ignored `.secrets/platform.txt` or set `OPENMATHOS_PLATFORM_KEY`. This credential acts across teams. Keep it out of chat and separate from project inference.

`melvyna doctor` checks location offline. `melvyna platform --team "TEAM" --project "PROJECT"` checks the named project and reads Ultramath availability using orgs, org_projects and model_catalog. The defaults are Costa Rica and melvynA. That catalog does not predict direct inference uptime. No project file reads, VM wake, chat or model generation occur.
