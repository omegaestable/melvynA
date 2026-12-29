# melvynA

Give the solver one precise mathematical question. Read the candidate proof or counterexample, the strongest result that survived scrutiny and the implication still missing. The [Erdős 200 notebook](docs/erdos-index.md) is the current research case. The [harness audit](docs/harness-audit.md) records what the agents actually contributed and where they failed.

## Send a standalone problem

Use Python 3.12 or 3.13 and uv. Install the locked environment, check it offline and configure a [project key](docs/open-math-os.md#credentials). Keep the statement and supporting material within the provider permissions for your research.

```sh
uv sync --locked --python 3.12
uv run --locked melvyna doctor --offline
uv run --locked melvyna ask examples/erdos200/polynomial-cutoff.md
```

The last command previews one Astra max request offline. On Windows, from the checkout, send the [next mathematical question](examples/erdos200/polynomial-cutoff.md) with

```powershell
.\ask.cmd examples/erdos200/polynomial-cutoff.md --erdos-200 --live
```

The [one-prompt command](docs/runner.md#one-standalone-question) sends only the supplied text. Choose `--model sol` for an independent proof attempt or `--model deepseek` for numerical checks, other approaches and literature leads. Pick the next question after reading the answer. The default OpenAI reservation limit is $10 per invocation. DeepSeek uses project quota. Keep `.melvyn/` private.

Responses go to `.melvyn/runs/ID/report/answer.md`. Use `--erdos-200` only for material that may enter future campaign theory as unverified evidence. See the [current research ledger](docs/erdos-200-ledger.md) and the [notebook](docs/erdos-index.md).

## Continuous Erdős 200 campaign

From the checkout, `.\erdos-continuous.cmd` previews the five private questions.
Run `.\erdos-continuous.cmd --live` to authorize one continuous campaign capped at **$200**.
Five independent Astra max attempts feed one Sol xhigh synthesis. Stalled work goes
through an Astra literature search and a second Sol assessment. See the
[launch, progress and recovery instructions](docs/runner.md#five-priority-campaign).

## Earlier team protocols

These commands retain their original rosters and may use Inkling, GLM or Kimi. Use `ask` for the current three-model workflow.

| Choose | When to use it |
| --- | --- |
| `solve FILE` | Start here. Two independent attempts, one author and targeted repairs. Up to 13 project calls. |
| `solve FILE --team` | Two arguments need reconciling or share a suspect premise. Two extra workers see both arguments. Up to 15 calls. |
| `solve FILE --blocker gap.json` | Kimi tackles one hard obstruction after two failed approaches. See the [example](examples/erdos200/screened-starts.json) and [optional Astra consultation](docs/runner.md#exceptional-consultation). |
| `run audit --problem FILE --proof DRAFT --live` | Check an existing proof with two blind readers. Declare prior contributor families as described in the [runner](docs/runner.md#choose-the-shortest-path). |
| `history --impact` | Inspect local reviewer flags, disagreement, missing answers, handoffs and resource use. Supply run IDs for a smaller audit. |

DeepSeek writes by default. `--author inkling` swaps the two author families. The other family and GLM 5.4 independently read the same completed version. A partial goes back for mathematics. A reviewer can be wrong, so check the disputed inference. Two passes qualify a candidate for expert reading. Verify correctness, novelty, TeX and Lean separately.

## Research and evaluation

- [Current handoff](docs/operations.md) covers interrupted runs, quota and Ultramath. Historical [Professor-first campaigns](docs/runner.md#professor-first-erdős-200) keep their original budgets.
- Start with the [paired olympiad control](examples/olympiad/README.md) and [validation record](docs/validation.md). Compare one author and a compact team with [matched public questions](docs/evaluation.md#matched-benchmark-ladder). Keep failed attempts and blanks.
- See the [research workflow](docs/research.md), [extended CLI and historical campaigns](docs/protocols.md) and [documentation index](docs/README.md). The older release predates `solve`.
