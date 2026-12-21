# melvynA

A proposed research harness for mathematicians working on open problems with [Open Math OS](https://www.openmathmodel.org/).

**Status — design, 21 December 2026.** The next milestone is an executable local workflow and a small, controlled First Proof replay. This checkout contains no working runner or benchmark scores yet.

The central question for each run is *what do we now understand, and what can we justify?* A useful outcome can be a counterexample, an independently checked reduction, a clearer explanation of an existing proof, or a precise account of the step that remains open.

| Start here | What it settles |
| --- | --- |
| [Research workflow](docs/research.md) | Roles, proof obligations, independent reviews, computation, Lean and the Professor |
| [Open Math OS field guide](docs/open-math-os.md) | API contracts, ten initial model assignments, discovery, quotas and native Ultramath |
| [Evaluation protocol](docs/evaluation.md) | First Proof inputs, baselines, rotations, scoring, contamination and failure tests |
| [Implementation plan](docs/plan.md) | Ordered work, acceptance tests and the boundaries between the next two sessions |

Open Math OS supplies all ordinary research roles. A deterministic scheduler controls the work. The **Professor** is a fixed OpenAI `gpt-6.3-astra` consultation reserved for a specific unresolved mathematical obstruction. It never chairs the council, grades its output or joins a rotation.

Keep credentials and unpublished mathematics out of Git. The proposed local setup uses `OPENMATHOS_API_KEY` and, only for escalation, `OPENAI_API_KEY`. See [credential handling](docs/open-math-os.md#credentials). There is no need to change a global editor or model configuration.
