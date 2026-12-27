# Research operator handoff · 27 December 2026

Work from the repository root with the locked virtual environment active. Read [current checks](validation.md), [the runner](runner.md) and the [provider guide](open-math-os.md). Keep all of `.melvyn/` private. Never pass a whole journal, prior grades or evaluation notes to a solver.

## Where to resume

For Erdős 200 read the [interrupted campaign audit](erdos-200-expert-audit.md)
and [grouping argument](erdos-200-grouping.md). Run
`melvyna health 13037b0aee714705` for the paused parent's journal totals and
`python examples/erdos200/replay_escalations.py` for the offline packing check.
Use `.\erdos-continuous.cmd` to preview a **new** $100 plan with Sol supervision.
A resume keeps the original policy. Neither a pending consultation nor a
successful replay authorizes spending. See the [new preset](runner.md#professor-first-erdős-200).

1. Review the pending working tree and [current validation](validation.md). Check assignment-specific evidence before recording a Professor task as resolved. A reviewed local lemma keeps its own scope. Its parent can remain open.
2. Run `melvyna history` for current local totals. Inspect existing work before launching a new run. For a Professor-first child use `melvyna recheck ID --export` to reconstruct the exact question, manuscript, obligations and two recorded reviews under `.melvyn/rechecks/`. This leaves the journal and original decision unchanged. Resume a full campaign through the parent only.
3. Preview `melvyna solve FILE` or `melvyna solve FILE --team`. The standard and expanded maxima are 13 and 21 direct calls. Add one for a qualified Kimi blocker. Only append `--live` within an authorized project allowance. No Professor is involved. Inspect the exact proof and reviewer checks under `.melvyn/runs/ID/report/`. When unsolved, read the best claim, missing implication, next test and earlier objections.
4. For comparative work start with the [paired control](../examples/olympiad/README.md) and the [benchmark ladder](evaluation.md#matched-benchmark-ladder). Use [bench match](evaluation.md#matched-comparisons-with-ultramath-and-astra) to reconstruct independent native and opening baselines. Keep the holdout untouched during prompt development. New paid campaigns require separate authorization and verified prices and quota under the [campaign protocol](runner.md#seven-hour-public-campaign).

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

Use `melvyna solve FILE --team --from-ultramath TRIAL` to preview a fresh direct investigation of the same question. It checks the exact input and recorded DeepSeek routing. The native answer enters as an unverified suggestion after independent work. Inspect omissions in the synthesis checkpoint. No Platform request is repeated by this command. Keep this outside the closed-book benchmark.

## Why these changes

The [ProofCouncil workflow](https://github.com/1stproof/batch-3/blob/5908aab1a1067d0e858294950537d0c471d7bb7f/batch-3-submissions/proofcouncil/docs/firstproof_batch3_workflow.md) informed the checked edit. An editor proposes one version before review. A separate comparison can restore the baseline or reopen a mathematical gap. The [Open Math Harness coordinator](https://github.com/openmathmodel/open-math-harness/blob/687f2a20dc6ff552d3c881e10910b46c13e84e2a/prompts/templates/agents/swarm/coordinator.md) informed the separate start and completion checks. A live advantage remains unmeasured.

At one local snapshot 262 live journals held 6,151 attempts, including 309 incomplete, 240 unknown, 48 pending and 25 failed. There were 266 replies without visible answers and 115 local deadlines. Of 39 native trials, 34 lacked a project record. Eight branch logs showed one reported start and three coordinator replies without a confirmed swarm. The missing records do not identify a cause. Historical runs span different protocols. Recompute before operational decisions.
