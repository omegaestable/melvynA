# melvynA

[**Download v1.0.0**](https://github.com/omegaestable/melvynA/releases/tag/v1.0.0) · [Research comparison](docs/comparison.md) · [CLI guide](docs/runner.md)

A local, BMAD-inspired research harness for mathematicians using [Open Math OS](https://www.openmathmodel.org/). Give it a conjecture, a manuscript or a specific task. The result is a private research record with the statement, attempted arguments, evidence, objections and next checks.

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

**Inkling 2 Small and GLM 5.3** start with matched questions. Specialists exchange findings in stages before the author drafts. **Muse Spark Open** is suspended. The other author family provides one blind review, and generated drafts need a second independent report before approval. **Kimi K3.1 Pro** works on hard lemmas and screens Professor consultations. Ordinary work and calibration exclude Kimi. See the [Platform credential and research instructions](docs/runner.md#platform-access).

In the [three-workflow comparison](docs/comparison.md), the collaborative council returned 47 complete answers from 60 calls. The Professor proposed a countable counterexample. Independent verification remains open.

### 100-agent council

```sh
uv run --locked melvyna bench fetch
uv run --locked melvyna council
uv run --locked melvyna council --live
```

The second command checks the roster and prints the plan. The third launches up to **100 separate requests** across ten panels with at most seven requests in flight. Use it only with a fresh allowance. See the [rotation and review rules](docs/runner.md#100-agent-council) and the separate [hyperfield argument and finite check](examples/singleton/README.md).

The **Professor** is fixed at OpenAI `gpt-6.3-astra`, maximum effort. It can receive one separately authorized, independently diagnosed mathematical blocker. Routine tasks and benchmarks have no Professor access.

Set `OPENMATHOS_API_KEY` or use the [ignored local credential file](docs/open-math-os.md#credentials). The following commands contact Open Math OS. Commands with `--live` consume project quota.

```sh
uv run --locked melvyna catalog
uv run --locked melvyna run audit --problem examples/squares/problem.md --proof examples/squares/flawed.md --profile three-family --effort low --live
```

For a focused lemma, `uv run --locked melvyna run research --quick --problem lemma.md --profile three-family --live` uses three calls with both reviews preserved. Use `uv run --locked melvyna usage` to inspect local request counts, reported tokens and latency without contacting a provider.

For an existing AI-assisted proof, declare every contributing project family with `--author-family` so that a contributor cannot review its own work. Two favorable reviews qualify a candidate for further mathematical scrutiny. Human acceptance remains separate.

| Guide | Contents |
| --- | --- |
| [Runner](docs/runner.md) | CLI recipes, permissions, recovery, tool isolation and scoring |
| [Research workflow](docs/research.md) | BMAD adaptation, roles, independent reviews, proof obligations and escalation |
| [Open Math OS](docs/open-math-os.md) | Live roster, direct API and credentials, optional Platform reference |
| [First Proof](docs/evaluation.md) | Inputs, rotations, grading and contamination controls |
| [Implementation plan](docs/plan.md) | Design rationale, acceptance criteria and publication boundary |

Keep credentials, private research, downloaded statements and raw model replies out of Git. The runner stores these artifacts locally. Publication requires a separate review.
