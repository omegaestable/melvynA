# Worked control · the equality case

For real `x, y`, the identity

$$
2(x^2+y^2)-(x+y)^2=(x-y)^2
$$

proves the inequality because every real square is nonnegative. Equality holds if and only if the square vanishes, equivalently `x = y`. These are two separate obligations.

[The flawed argument](flawed.md) divides by the square. That move is valid off the diagonal, where it proves a strict inequality. At `x = y = 0` it reads `0/0`. The original theorem survives the objection. [The corrected proof](correct.md) keeps the identity before division.

## Reproduce the checks

From the repository root, `uv run --locked melvyna demo` runs scripted reviewers on these exact fixtures and computes the gap at every integer pair in `[-8,8]²`. There are 289 pairs and 17 equalities. The enumeration supplies regression cases. It cannot establish the real theorem. The demo refuses edited fixtures.

The hand-written [Lean source](Squares.lean) proves `squares_bound` and `squares_eq` separately over the reals. The [toolchain](../lean-toolchain) and [Lake configuration](../lakefile.toml) pin Lean and mathlib. From the parent `examples/` directory, with Elan and network access for the dependencies, the reproduction recipe is

```sh
lake update
lake exe cache get
lake env lean squares/Squares.lean
```

Inspect both `#print axioms` lines. In the tested environment they listed only `propext`, `Classical.choice` and `Quot.sound`. The [fixed header](Bound.lean.in) intentionally contains just the inequality. A proof of that header leaves the equality obligation open. Only run trusted source directly on the host. The CLI uses a pinned, isolated image for generated proof bodies.

[The sample source card](source.json) is a local transcription for exercising literature matching. The version and locator are specific to this example. It carries no external attribution.
