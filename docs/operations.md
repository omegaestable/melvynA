# Research operator handoff · 29 December 2026

Work from the repository root with the locked virtual environment active. Read [current checks](validation.md), [the runner](runner.md) and the [provider guide](open-math-os.md). Keep all of `.melvyn/` private. Never pass a whole journal, prior grades or evaluation notes to a solver.

## Where to resume

For the new [five-priority campaign](runner.md#five-priority-campaign), preview
`.\erdos-continuous.cmd`. Adding `--live` allocates up to $200 once. The parent ID
is printed and saved in `.melvyn/erdos-five/parent.json`. Use
`.\erdos-continuous.cmd --resume ID --live` after a graceful pause.
Open `.melvyn/runs/ID/report/index.md` for the latest proposal, remaining obstacle
and per-stage changes. The [pre-run mathematics](erdos-200-five-review.md)
discards the middle range of P23 and leaves both tails open.

## Standalone work

Start with the [current ledger](erdos-200-ledger.md). The private index in `.melvyn/blind-index.md` ranks five questions and maps earlier work to them. P21 is selected. The local theory snapshot is in `.melvyn/ledger/current/theory.db`. A standalone request reads only its prompt. The snapshot and other replies are never appended automatically.

For current work use [one standalone question](runner.md#one-standalone-question) at a time. The [next prompt](../examples/erdos200/polynomial-cutoff.md) is self-contained. Sol and Astra work on the argument. Choose their most useful computational or literature tests for separate DeepSeek prompts. Inspect the surviving derivation and include the exact needed premises in each new question. No automatic generation follows a response.

## Historical campaigns

Start with the [Erdős 200 index](erdos-index.md). The latest parent `17c12978899b47bf` is paused. Its 50 dispatches included two Astra answers, no Sol calls and twelve Kimi calls. Six Kimi calls returned usable answers, five ended in HTTP 524 and one was interrupted. The journal reports $18.176 reserved and no confirmed OpenAI charges. Do not infer a refund or retry from the incomplete calls.

The earlier parent `1c919ee3408b49a2` contains a delivered Astra proposal, an unsent Sol request and an interrupted Kimi response. The prior parent `489ab72fb1744a9f` includes a pending Kimi call in `89c74e2f4cab4498`. Keep prior journals and budgets separate.

```powershell
melvyna health 17c12978899b47bf
melvyna campaign-index 1c919ee3408b49a2
melvyna history --impact 080f64c6197d49c4 922dae6e768446ad
```

The [three-hour audit](erdos-200-three-hour-audit.md), [rare-start bound](erdos-200-sparse-hits.md) and [two-sum test](erdos-200-two-sums.md) give the mathematical background. The earlier sizing replay remains at `python examples/erdos200/replay_expert_led.py`. The [historical preset](runner.md#professor-first-erdős-200) uses the Kimi roster. Resuming keeps the original policy. No old receipt authorizes spending.

1. Review the pending working tree and [current validation](validation.md). Check assignment-specific evidence before recording a Professor task as resolved. A reviewed local lemma keeps its own scope. Its parent can remain open.
2. Run `melvyna history` for current local totals. Inspect existing work before launching a new run. For a Professor-first child use `melvyna recheck ID --export` to reconstruct the exact question, manuscript, obligations and two recorded reviews under `.melvyn/rechecks/`. This leaves the journal and original decision unchanged. Resume a full campaign through the parent only.
3. Preview `melvyna solve FILE` or `melvyna solve FILE --team`. The standard and compact team maxima are 13 and 15 direct calls. Add one for a qualified Kimi blocker. Only append `--live` within an authorized project allowance. A [standalone consultation](runner.md#exceptional-consultation) needs separate budget flags. Inspect the exact proof and reviewer checks under `.melvyn/runs/ID/report/`. When unsolved, read the best claim, missing implication, next test and earlier objections.
4. For comparative work start with the [paired control](../examples/olympiad/README.md) and the [benchmark ladder](evaluation.md#matched-benchmark-ladder). Use [bench match](evaluation.md#matched-comparisons-with-ultramath-and-astra) to reconstruct independent native and opening baselines. Keep the holdout untouched during prompt development. New paid campaigns require separate authorization and verified prices and quota under the [campaign protocol](protocols.md#seven-hour-public-campaign).

~~~powershell
$env:FIRSTPROOF_REHEARSE='1'
python -m pytest -q
ruff check src tests
ruff format --check src tests
git diff --check
~~~

## Use Ultramath on one question

For a team owner, `melvyna platform --capacity` checks VM state without waking it, the caller's private-project cap and the team-wide private project count. The total across all members cannot determine an individual's remaining slots. A `private_projects_cap` refusal requires capacity before another launch. Do not delete existing projects or change account limits without authorization.

`melvyna platform` and `melvyna ultramath FILE --members 8 --minutes 10` are read-only previews. Check the current [API reference](https://os.openmathmodel.org/v1/doc). The Platform advertised up to 16 members on December 26. Member count is a request to the coordinator. Only an authorized `--live` trial creates a fresh private project and sends the problem. Platform quota is separate.

Inspect `.melvyn/native/TRIAL/index.md`. Require a recorded swarm start, reported membership, matching end and final coordinator answer. A coordinator-only reply cannot enter the research team. A stop request leaves termination unconfirmed. Check the project before repeating any uncertain action.

The default observation window starts at dispatch and adds 180 seconds to the requested swarm duration. A slow coordinator can consume all of that time before starting the swarm. For a new block, `--startup-seconds 300` on both `ultramath` and `bench match` credits up to five minutes of observed startup delay once a start is reported. The maximum allowed credit is 600 seconds. This changes the observation window and leaves the requested member count, working time and message count unchanged. Freeze the same setting on every trial. Existing trials keep their original deadlines.

Use `melvyna solve FILE --team --from-ultramath TRIAL` to preview a fresh direct investigation of the same question. It checks the exact input and recorded DeepSeek routing. The native answer enters as an unverified suggestion after independent work. Inspect omissions in the author packet checkpoint. No Platform request is repeated by this command. Keep this outside the closed-book benchmark.

## Reading the evidence

The [audit](harness-audit.md) gives live and offline denominators. The [Open Math Harness coordinator](https://github.com/openmathmodel/open-math-harness/blob/687f2a20dc6ff552d3c881e10910b46c13e84e2a/prompts/templates/agents/swarm/coordinator.md) informed the separate start and completion checks. A project refusal tells us nothing about mathematical performance.
