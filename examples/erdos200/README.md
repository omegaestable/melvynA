# Finite primitive rough composite progressions

For the next standalone problem, preview `melvyna ask examples/erdos200/polynomial-cutoff.md --erdos-200`. See the [current mathematical ledger](../../docs/erdos-200-ledger.md), [derivations](../../docs/erdos-200-derivations.md) and [one-prompt workflow](../../docs/runner.md#one-standalone-question).

For the earlier [screened-start test](../../docs/erdos-200-screened-starts.md), use [the exact question](screened-starts.md) and [blocker](screened-starts.json). Run `python examples/erdos200/screened_starts.py` for the small finite counts. The [grid question](grid-question.md) and [proof](grid-proof.md) isolate the polynomial estimate for separate blind review. These files carry no general prime-count bound.


This experiment searches for `k`-term progressions of composite integers
whose prime factors all exceed `k` and whose first term is coprime to their
positive difference. It verifies a finite boundary of the countermodel
discussion in [the research note](../../docs/erdos-200-local-obstruction.md).
It is not a search for prime progressions and cannot establish an infinite
family or an asymptotic height bound.

Run from the repository root with Python 3.12 or 3.13:

```text
python examples/erdos200/primitive_rough.py --limit 2000000 --max-k 14
```

The recorded output is [primitive_rough_results.json](primitive_rough_results.json).
For each `k=2,...,14`, the endpoint shown is the **least** endpoint of a
progression satisfying the stated conditions, found by exhaustive search
up to the specified limit. If no witness is found, the program reports
`null`; that only rules out endpoints up to the limit. The search includes
all admissible differences because each prime at most `k` must divide the
difference of a `k`-rough `k`-term progression: otherwise the terms cover
all residues modulo that prime. It tests starts with bitsets, then checks
the gcd condition exactly.

The independent direct enumeration in
[test_erdos200.py](../../tests/test_erdos200.py) tries every difference for
`k=3,4,5,6` through endpoint 900 and confirms the minimum returned by the
bitset implementation. The same test file checks a separate explicit
five-term example and the local two-variable sieve density exactly.

## Fixed-endpoint sieve

Run `python examples/erdos200/endpoint_experiment.py` for a separate exact
finite check of the prime-endpoint reduction. For the prime endpoint
`999983`, cutoff `floor(sqrt(M))`, and lengths `4,5,6,7`, it enumerates
all permitted normalized differences and obtains respectively `439, 34,
3, 0` survivors. It independently checks the survivors with a primality
table and reports the bad-prime histogram and signed singleton projection
sums. The period-mean prediction is shown as a floating-point diagnostic;
the counts and checks are exact. These four cases do not imply an
asymptotic bound.

## Replaying the controls

From the repository root run `python -m examples.erdos200.b1_scan --max-k 16`
for the fixed single-difference sweep. The three finite scripts share
[exact integer arithmetic](../../src/melvyna/arithmetic.py). An empty
difference interval gives zero survivors and empty projection lists.
The [public regression suite](../../tests/test_maintenance.py) checks the
sieve by trial division and compares the entire saved search with its replay.
Use UTF-8 without a byte order mark when regenerating the JSON.

The campaign uses [ENDPOINT_SLICE](../../src/melvyna/research_memory.py)
and [WEIGHTED_NORMALIZATION](../../src/melvyna/erdos_program.py) for new
claim graphs. The historical notes and weighted input packet remain frozen.
The approximation error and signed sum are separate open questions.
