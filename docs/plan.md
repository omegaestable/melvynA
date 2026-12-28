# Maintaining the runner

Start with the [measured bottlenecks](harness-audit.md). A useful change eliminates work, preserves a mathematical implication or catches a real error. Compare one change at a time when possible.

| Change | Start here | Regression to rule out |
| --- | --- | --- |
| Single problem or research team | `planning.solve_manifest`, `solution`, `team`, `workflows.finish` | Lost hypotheses, repeated partials, review contamination |
| Escalation | `expert.gate_receipt`, `scheduler`, `funding` | Wrong packet or model, stale diagnosis, unfunded call or duplicate dispatch |
| Erdős 200 | `director.prepare`, `packets.freeze`, `tasks`, `scoped` | More than one active new priority, a retired task revived or a local result closing its parent |
| Assessment | `impact`, `ladder`, `matching` | Missing blanks, unmatched versions, changed historical prompts or leaked labels |

## Check a change

From the locked environment, run the relevant fixtures and then the suite.

```powershell
python -m pytest -q tests/test_focus.py tests/test_expert_led.py tests/test_matching.py
$env:FIRSTPROOF_REHEARSE='1'
python -m pytest -q
ruff check src tests examples
ruff format --check src tests examples
git diff --check
```

Use temporary journals and scripted providers for tests. Rebuild old manifests with their own protocol. Verify replay without network calls. Keep new behavior explicit in the frozen manifest. Preserve unanswered requests for reconciliation.

Before a live comparison, freeze the [evaluation protocol](evaluation.md). Check both members of the paired control, the exact denominator and the approved provider limits. Report mathematical scope, attributable improvements, elapsed time, requests and missing usage separately. Keep unpublished proofs and all grading keys private.
