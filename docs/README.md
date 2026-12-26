# Documentation

- [Operator guide and research handoff](operations.md) and [matched benchmark ladder](evaluation.md#matched-benchmark-ladder)
- [Runner and authorization](runner.md), [provider guide](open-math-os.md) and [current checks](validation.md)
- [Research workflow](research.md), [evaluation protocol](evaluation.md) and [paired control](../examples/olympiad/README.md)
- [Professor-first migration](professor-first.md) and [original build plan](plan.md)
- [Erdős 200 notes](erdos-index.md), [hyperfield counterexample](hyperfield-counterexample.md), [workshop](workshop.md), [comparison](comparison.md) and [council](council.md)
- [Historical runner](runner-2026-12-25.md) and [dated validation evidence](validation-2026-12-25.md)

## Scripts and examples

[firstproof-seven-hours.cmd](../firstproof-seven-hours.cmd) runs the public replay, status and grading CLI. [erdos-six-hours.cmd](../erdos-six-hours.cmd) supplies the separate continuous weighted-conductor preset with a $50 ceiling and no opening. Both forward arguments. Review the relevant preset before any live flag.

[Squares](../examples/squares/README.md) contains proof, defect, source and Lean controls. [Graph audit](../examples/graph-audit/README.md), [quotient](../examples/quotient/README.md) and [singleton](../examples/singleton/README.md) preserve specific checks and handoffs. The [Lake file](../examples/lakefile.toml) and [toolchain](../examples/lean-toolchain) support formal examples. [Hyperfield postdocs](../examples/hyperfield/postdocs.py) runs a separate Sol experiment. [Erdős experiments](../examples/erdos200/README.md) include finite scans, the weighted blocker and saved rough-number results. Keep checkers and these guides outside solver packets.
