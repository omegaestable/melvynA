# Working in melvynA

This repository supports research mathematicians. Keep the exact question, the best justified result and the remaining obstacle easy to find. Read [the local runner guide](docs/runner.md) for current behavior and [the validation record](docs/validation.md) before interpreting results.

For operational handoff use [the operator guide](docs/operations.md). It distinguishes offline checks, catalog previews, project generations, native swarms and separately authorized paid campaigns.

## Objective

Solve the exact problem. Start with `melvyna solve FILE` for a new question. Use the same solution policy and review loop for general research, controls and coordinated campaigns. Preserve historical comparisons as frozen experiments.

Agents may contribute incomplete mathematics. The group must try to close the missing implication or find a different route. Route incomplete drafts to a fresh mathematical attempt. Send a complete revision to two independent reviewers with the original question. Retain prior attempts privately. Lead the final report with a full candidate, an unsolved result or a specific blocker. Keep theorem correctness, review votes, TeX compilation and Lean verification separate.

Before scaling up, check the [paired olympiad control](examples/olympiad/README.md). Record failures and blanks across all assigned tasks. Never promote a result on the strength of response counts, elapsed time, novelty scores or a vote on a sublemma.

## Where to start

- For implementation, read [the ordered plan](docs/plan.md). For mathematical work, choose the shortest applicable [research workflow](docs/research.md).
- Before provider work, read [the Open Math OS guide](docs/open-math-os.md). Check the [current API reference](https://os.openmathmodel.org/v1/doc) and the enabled catalog when live work is in scope. Run discovery before assigning roles. Record changes to IDs, effort choices and input modalities.
- For experiments, the host reads [the evaluation protocol](docs/evaluation.md). Give a solver only its frozen task bundle. The design documents contain evaluator information and must stay outside solver and blind-review contexts.

## Research practice

1. Preserve the source statement and hypotheses. Keep alternative definitions and strengthened or weakened claims explicit. Track who contributed each idea.
2. Link every nontrivial assertion to a derivation, checked source, reproducible computation, formal declaration or open obligation. Distinguish an unsuccessful proof from a counterexample.
3. Require two independent, blind natural-language reports on the same candidate version. A model's verdict cannot certify a Lean build. Verify the target as well as the proof.
4. Preserve prior attempts and invalidate conclusions affected by a newly found gap. End a session with what changed, the strongest supported claim, the precise unresolved step and a concrete next test.

## Provider boundaries

- For a joint draft use one active contributor family, the other active family and GLM 5.4 as blind reviewers. Rotate Inkling 2 Small and DeepSeek V4.1 Flash on matched tasks. GLM 5.4 is an independent referee. Muse Spark Open is historical only. Reserve Kimi K3.1 Pro for hard mathematical postdoc work and require its attempt before escalation. Keep historical records readable. Discovery never grants permission to add another worker. Use direct project-scoped Open Math OS inference.
- Keep the Professor fixed at `gpt-6.3-astra` with maximum reasoning effort, outside rotation. A separately authorized new full First Proof campaign or continuous Erdős 200 campaign with `--professor-first` opens each selected case once with the exact statement and solving instructions. All later calls and standalone consultations require a qualifying hard mathematical blocker after Kimi. Never count the opening as a blocker attempt. No routine reviews, benchmark grading, smoke generations or automatic model upgrades.
- Keep credentials local. Do not inspect or print editor buffers to find keys. Never send raw repository contents or private run logs as a prompt. Keep model and platform credentials separate from OpenAI and from generated programs.
- Separate offline, live and externally published results. Identify actual checks, unavailable tools, incurred costs and unresolved errors. Respect the current user's requested phase.
