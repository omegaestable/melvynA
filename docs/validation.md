# Validation and evidence

For the new protocol run the offline checks from the repository root with the locked environment.

~~~sh
python -m pytest -q
ruff check src tests
ruff format --check src tests
~~~

The [campaign fixtures](../tests/test_campaign.py) exercise routing, budget rejection, both branches, revision, blind packets, source gaps, concurrent continuation claims and interrupted reservations. The [paired control](../examples/olympiad/README.md) includes a least-sum descent and an explicit shifted witness. Scripted proof comparisons are plumbing checks. They provide no model score, external grade or Lean evidence.

See the [dated validation archive](validation-2026-12-25.md) for previous live controls, historical rehearsals, usage, errors and limitations. Never transfer prior votes, prices or grades to a new manifest.

## 25 December 2026 - isolated offline checks

The default suite passed 211 tests and skipped four. Both opt-in 30-case public rehearsals then passed using local pinned sources and scripted responses. The other two fixtures require private historical artifacts omitted from this worktree. Ruff lint and format checks passed. A Windows checkout exposed a CRLF mismatch in the trusted Lean header parser. The repaired mock checks the original header bytes. No Lean build was performed.

All 30 public statements imported. The ten saved legacy plans and their aggregate fingerprint matched a read-only reconstruction using the original sample and saved catalog. The new ten-case configuration rotates five authors per family, reserves $27.1184 at the example ceilings and permits at most 501 project requests. The tested cancellation left a committed reservation and a second scheduler could not repeat the dispatch.

No live discovery, billing check, inference, publication or human grading was performed. Source completeness, disguised circular premises, independence of mathematical ideas and the substance of failed methods still require mathematical inspection. A useful next test is a separately authorized, blinded comparison of supplied full proofs with versions missing one decisive dependency.
