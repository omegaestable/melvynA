# Working in melvynA

This repository supports research mathematicians. Keep the exact question, the best justified result and the remaining obstacle easy to find. The kickoff deliverables are specifications. Check the current tree before assuming any command or provider integration exists.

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

- Use project-scoped direct Open Math OS inference for controlled worker assignments. Native Ultramath uses the separate Platform API and cannot guarantee a member assignment.
- Keep the Professor fixed at `gpt-6.3-astra` with maximum reasoning effort, outside rotation. Only a qualifying mathematical blocker may reach it. No routine reviews, benchmark grading, smoke generations or automatic model upgrades.
- Keep credentials local. Do not inspect or print editor buffers to find keys. Never send raw repository contents or private run logs as a prompt. Keep model and platform credentials separate from OpenAI and from generated programs.
- Separate offline, live and externally published results. Identify actual checks, unavailable tools, incurred costs and unresolved errors. Respect the current user's requested phase.
