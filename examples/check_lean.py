"""Check trusted repository examples with the pinned Lake environment."""

import subprocess
from pathlib import Path

from melvyna.tooling import audit_axioms

EXAMPLES = Path(__file__).resolve().parent
TARGETS = {
    "squares/Squares.lean": ("squares_bound", "squares_eq"),
    "quotient/Quotient.lean": ("QuotientExample.lift_zero", "QuotientExample.quotient_cubic"),
}


def main():
    for source, names in TARGETS.items():
        result = subprocess.run(
            ["lake", "env", "lean", source],
            cwd=EXAMPLES,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
        )
        print(result.stdout, flush=True)
        result.check_returncode()
        for name in names:
            if not audit_axioms(name, result.stdout):
                raise SystemExit(f"Missing or unacceptable axiom report for {name}")


if __name__ == "__main__":
    main()
