# melvynA

Give the solver one precise mathematical question. Read the candidate proof or counterexample, the strongest result that survived scrutiny and the implication still missing. The [Erdős 200 notebook](docs/erdos-index.md) is the current research case. The [harness audit](docs/harness-audit.md) records what the agents actually contributed and where they failed.

## Solve a question

Use Python 3.12 or 3.13 and uv. Install the locked environment, check it offline and configure a [project key](docs/open-math-os.md#credentials). Keep the statement and supporting material within the provider permissions for your research.

```sh
uv sync --locked --python 3.12
uv run --locked melvyna doctor --offline
uv run --locked melvyna solve question.md
```

The last command previews the author, reviewers and limits using catalog discovery. Append `--live` to send the problem to Open Math OS. Open the printed `.melvyn/runs/ID/report/index.md`. Keep the entire `.melvyn/` directory private.

| Choose | When to use it |
| --- | --- |
| `solve FILE` | Start here. Two independent attempts, one author and targeted repairs. Up to 13 project calls. |
| `solve FILE --team` | Two arguments need reconciling or share a suspect premise. Two extra workers see both arguments. Up to 15 calls. |
| `solve FILE --blocker gap.json` | Kimi tackles one hard obstruction after two failed approaches. See the [example](examples/erdos200/screened-starts.json) and [optional Astra consultation](docs/runner.md#exceptional-consultation). |
| `run audit --problem FILE --proof DRAFT --live` | Check an existing proof with two blind readers. Declare prior contributor families as described in the [runner](docs/runner.md#choose-the-shortest-path). |
| `history --impact` | Inspect local reviewer flags, disagreement, missing answers, handoffs and resource use. Supply run IDs for a smaller audit. |

DeepSeek writes by default. `--author inkling` swaps the two author families. The other family and GLM 5.4 independently read the same completed version. A partial goes back for mathematics. A reviewer can be wrong, so check the disputed inference. Two passes qualify a candidate for expert reading. Verify correctness, novelty, TeX and Lean separately.

## Research and evaluation

- [Current handoff](docs/operations.md) covers interrupted runs, quota and Ultramath. [Erdős 200](docs/runner.md#professor-first-erdős-200) has a separately funded continuous launcher. No spending is scheduled by time.
- Start with the [paired olympiad control](examples/olympiad/README.md) and [validation record](docs/validation.md). Compare one author and a compact team with [matched public questions](docs/evaluation.md#matched-benchmark-ladder). Keep failed attempts and blanks.
- See the [research workflow](docs/research.md), [extended CLI and historical campaigns](docs/protocols.md) and [documentation index](docs/README.md). The older release predates `solve`.
