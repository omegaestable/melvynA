# melvynA

Give melvynA a mathematical question in a UTF-8 text file. The solver tries to prove it and to find a counterexample. It returns a full candidate after two independent reviews, or tells you the question remains unsolved.

## Solve one problem

From this checkout with Python 3.12 or 3.13 and uv installed, run the offline checks.

```sh
uv sync --locked --python 3.12
uv run --locked melvyna doctor --offline
uv run --locked pytest -q
```

Configure an [Open Math OS project key](docs/open-math-os.md#credentials). The first command below previews the worker assignments and request ceiling. The second sends the question to the project models.

```sh
uv run --locked melvyna solve question.md
uv run --locked melvyna solve question.md --live
```

Open the printed `.melvyn/runs/ID/report/index.md`. Check the exact statement and the proof. Two reviewer passes qualify a candidate for scrutiny. They cannot certify truth, novelty, TeX compilation or a Lean build.

## How the solver works

1. Two workers independently try a proof and a counterexample. The author combines their findings and must address every part of the original question.
2. When a draft stops at a lemma, a fresh worker attacks the missing inference. The author gets up to two rewrites.
3. For each complete draft, two independent families see the question and identical manuscript. An objection reopens the argument. The final candidate must pass both reviews on the same version.

A standard solve uses at most 13 project calls and no OpenAI budget. The default author is DeepSeek. Use `--author inkling` to reverse the two families. Use `--blocker gap.json` only for a [qualified hard obstruction](docs/runner.md#exceptional-consultation). Private journals retain failed attempts and intermediate work.

For a hard problem, preview `melvyna solve question.md --team`. Up to 21 project calls cover independent approaches, a test of the missing implication, a counterexample search, synthesis, a checked edit and the same review loop. The [operator guide](docs/operations.md) covers Ultramath, recovering old reviews, and a matched comparison on qualifying-exam problems. Start with `melvyna history` for the local failure and outcome counts.

## Check the system before scaling up

Start with the [paired olympiad control](examples/olympiad/README.md). One constant changes a true theorem into a false one. Both authors must handle both questions. Read the [validation record](docs/validation.md) for the checks and limitations.

| Goal | Entry point |
| --- | --- |
| Audit a supplied proof, add sources or run a tool | [Runner guide](docs/runner.md#choose-the-shortest-path) |
| Inspect an interrupted run | [Status and recovery](docs/runner.md#read-resume-and-assess) |
| Compare the team with standalone Ultramath or measure changes from an Astra opening | [Matched screens, historical ProofCouncil scores and blind grading](docs/evaluation.md#matched-comparisons-with-ultramath-and-astra) |
| Work on the unresolved prime progression problem | [Mathematical audit](docs/erdos-200-campaign-audit.md), [continuous launcher](docs/runner.md#professor-first-erd?s-200) and [six-hour preset](docs/runner.md#six-hour-continuous-preset) |
| Evaluate on 30 public research questions | [First Proof campaign](docs/runner.md#seven-hour-public-campaign) and [grading protocol](docs/evaluation.md) |
| Understand the research process or earlier experiments | [Research workflow](docs/research.md) and [historical comparisons](docs/comparison.md) |

See the [documentation index](docs/README.md). New full First Proof runs require a separately funded Professor opening per case, one shared blocker reserve and project quota confirmation. The long campaigns have their own authorization, quota and recovery rules. Preview them before launch. Keep credentials, live journals, unpublished work and downloaded benchmark material out of Git. The [older release](https://github.com/omegaestable/melvynA/releases/tag/v1.0.0) predates the solve command.
