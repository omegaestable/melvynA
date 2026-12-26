# melvynA

[**Download v1.0.0**](https://github.com/omegaestable/melvynA/releases/tag/v1.0.0) · [Research comparison](docs/comparison.md) · [CLI guide](docs/runner.md)

A local, BMAD-inspired research harness for mathematicians using [Open Math OS](https://www.openmathmodel.org/). Give it a conjecture, a manuscript or a specific task. The result is a private research record with the statement, attempted arguments, evidence, objections and next checks.

## Autonomous research in this checkout

For the [seven-hour collaborative First Proof campaign](docs/runner.md#seven-hour-public-campaign), preview with `.\firstproof-seven-hours.cmd --full --fetch`. Both teams aim to solve the full problem. Only complete candidates with two independent passes enter grading. Open `results.md` in the campaign directory for the outcome. The guide covers the separate OpenAI authorization and native Platform quota.

Preview the six-hour Erdős 200 campaign with `.\erdos-six-hours.cmd`. The [runner guide](docs/runner.md#six-hour-continuous-preset) explains authorization, allocation ceilings, monitoring and safe resume. The [weighted-conductor program](docs/erdos-200-weighted-program.md) separates the recovered candidate from the remaining signed-correlation problem. See the [offline checks](docs/validation.md#continuous-research-campaigns--offline) before interpreting results. These changes are in the working tree and have not been published in the linked release.

## First run

With Python 3.12 or 3.13, install the downloaded wheel and run the bundled proof checks from any working directory.

```sh
python -m pip install melvyna-1.0.0-py3-none-any.whl
melvyna --version
melvyna demo
```

For a source checkout, run the following commands from the repository root.

```sh
uv sync --locked --python 3.12
uv run --locked melvyna doctor --offline
uv run --locked melvyna demo
uv run --locked pytest -q
```

Open the printed `.melvyn/runs/<id>/report/index.md`. The [worked example](examples/squares/README.md) checks an inequality and its equality condition. The demo replays fixed referee forms and computes 289 exact cases. It uses no account or network. A second [worked example](examples/quotient/README.md) gives a Lean-checked result for a restricted class of hyperfields. [Validation results](docs/validation.md) distinguish these controls from live inference.

## Research with the project team

**Inkling 2 Small and DeepSeek V4.1 Flash** start with matched questions. Specialists exchange findings in stages before the author drafts. **GLM 5.3** and the other author family independently review the same draft. Missing reviews leave the manuscript open. **Kimi K3.1 Pro** works on hard lemmas and screens Professor consultations. Ordinary work and calibration exclude Kimi. See the [Platform credential and research instructions](docs/runner.md#platform-access).

In the [three-workflow comparison](docs/comparison.md), the collaborative council returned 47 complete answers from 60 calls. The Professor proposed a countable counterexample. Independent verification remains open.

### Try two solved First Proof questions

The [workshop](docs/runner.md#first-proof-workshop) pairs DeepSeek and Inkling on the hyperfield and entropy problems. Kimi extracts usable mathematics from each pair of attempts and sets two different follow-up tasks. The students can challenge the postdoc before drafting. Each panel has two blind reviewers.

```sh
uv run --locked melvyna bench fetch
uv run --locked melvyna bench plan --suite firstproof-workshop --out .melvyn/workshop.json
uv run --locked melvyna bench run --manifest .melvyn/workshop.json --live
uv run --locked melvyna status RUN_ID
```

The live command allows 32 project requests. Use `report RUN_ID` to rebuild the record locally. A [separate research continuation](docs/runner.md#first-proof-workshop) can request feedback and assignments from the Professor after an independently diagnosed blocker and a fresh Kimi attempt. The original benchmark stays frozen. See [what the students caught](docs/workshop.md) in the first run.

### 200-assignment council

```sh
uv run --locked melvyna bench fetch
uv run --locked melvyna council
uv run --locked melvyna council --live
```

The second command checks the roster and prints the plan. The third launches up to **200 separate requests** across ten panels of 20 roles with at most seven requests in flight. Use it only with a fresh allowance. See the [rotation and review rules](docs/runner.md#200-assignment-council) and the separate [hyperfield argument and finite check](examples/singleton/README.md).

For the prime progression question, use `melvyna council --erdos-200` to inspect the plan and add `--live` for the full run. This profile uses a single public arXiv search shared by ten literature specialists. Each model has a separate cooldown. The report distinguishes planned assignments, actual dispatches and completed responses.

For [connected research](docs/runner.md#connected-research), use `run research --from-council RUN --blocker gap.json --live` to continue from complete Kimi reports. The private report links each contribution to the findings it received and the ones it credits. A separately budgeted Sol exchange develops Kimi's argument and returns the result to Kimi.

The **Professor** is fixed at OpenAI `gpt-6.3-astra`, maximum effort, with a default ceiling of 128,000 output tokens. Each authorized follow-up requires a fresh diagnosis and a narrower question. Routine tasks and benchmarks have no Professor access.

Set `OPENMATHOS_API_KEY` or use the [ignored local credential file](docs/open-math-os.md#credentials). The following commands contact Open Math OS. Commands with `--live` consume project quota.

```sh
uv run --locked melvyna catalog
uv run --locked melvyna run audit --problem examples/squares/problem.md --proof examples/squares/flawed.md --profile three-family --effort low --live
```

For a focused lemma, `uv run --locked melvyna run research --quick --problem lemma.md --profile three-family --live` uses three calls with both reviews preserved. Use `uv run --locked melvyna usage` to inspect local request counts, reported tokens and latency without contacting a provider.

Full research searches supplied sources before drafting. To add up to three unverified arXiv leads, specify a public query. Only that query goes to arXiv. If a worker returns a gateway error, the harness preserves useful notes and records the missing work. Use [bounded retries](docs/runner.md#read-resume-and-assess) only with spare quota.

```sh
uv run --locked melvyna run research --problem examples/squares/problem.md --source examples/squares/source.json --hypothesis "x and y are real" --arxiv-query "ti:pythagorean" --live
```

For an existing AI-assisted proof, declare every contributing project family with `--author-family` so that a contributor cannot review its own work. Two favorable reviews qualify a candidate for further mathematical scrutiny. Human acceptance remains separate.

| Guide | Contents |
| --- | --- |
| [Runner](docs/runner.md) | CLI recipes, permissions, recovery, tool isolation and scoring |
| [Research workflow](docs/research.md) | BMAD adaptation, roles, independent reviews, proof obligations and escalation |
| [Open Math OS](docs/open-math-os.md) | Live roster, direct API and credentials, optional Platform reference |
| [First Proof](docs/evaluation.md) | Inputs, rotations, grading and contamination controls |
| [Implementation plan](docs/plan.md) | Design rationale, acceptance criteria and publication boundary |

Keep credentials, private research, downloaded statements and raw model replies out of Git. The runner stores these artifacts locally. Publication requires a separate review.
