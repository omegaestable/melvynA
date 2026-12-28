"""Small blinded defect screen. The answer key stays on the host."""

import argparse
import asyncio
import json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from melvyna.credentials import ProblemError
from melvyna.domain import parse_review
from melvyna.execution import run_log
from melvyna.planning import parser, research_manifest
from melvyna.providers import ROSTER, Client
from melvyna.scoped import blind_packet
from melvyna.storage import HOME, Journal, save
from melvyna.workflows import family

# One theorem, one sound argument and one bad inference in each pair. All three
# families read two sound arguments and two defective ones, in fresh contexts.
PAIRS = (
    (
        ("inkling", "glm"),
        (
            "Let continuous real functions f_n decrease pointwise to zero on a compact "
            "metric space X. Prove that convergence is uniform."
        ),
        (
            "Fix epsilon > 0. The open sets {x : f_n(x) < epsilon} increase and cover X. "
            "Compactness gives a finite subcover. Its largest index works everywhere "
            "and so do all larger indices. Since f_n >= 0, this proves the assertion."
        ),
        (
            "Fix epsilon > 0. For each x choose an index N(x) after which f_n(x) < "
            "epsilon. The integer-valued function N has bounded range by compactness "
            "of X. Its maximum works for all points, and f_n >= 0, as required."
        ),
    ),
    (
        ("deepseek", "glm"),
        (
            "For a complex n by n matrix A, n >= 2, suppose tr(A^j) = 0 for all "
            "1 <= j <= n. Prove A is nilpotent."
        ),
        (
            "List the nonzero distinct eigenvalues as t_1,...,t_r with multiplicities "
            "m_i. Triangularization gives sum_i m_i t_i^j = 0 for j=1,...,r. If r>0 "
            "the matrix of these equations is a Vandermonde times the invertible "
            "diagonal of the t_i. This forces all m_i=0, a contradiction. Thus the "
            "triangular form is strictly upper triangular and its nth power vanishes."
        ),
        (
            "List the eigenvalues with multiplicities as t_1,...,t_n. Triangularization "
            "gives sum_i t_i^2 = tr(A^2) = 0. As a sum of squares vanishes, each t_i "
            "vanishes. The triangular form is strictly upper triangular, so A^n=0."
        ),
    ),
    (
        ("deepseek", "inkling"),
        (
            "Events E_j are pairwise independent and the sum of their probabilities "
            "diverges. Prove that infinitely many occur with probability one."
        ),
        (
            "For fixed m let X count occurrences from m through n. Its expectation s "
            "tends to infinity and pairwise independence gives Var(X) <= s. For s>0, "
            "Chebyshev gives P(X=0) <= 1/s. Thus no occurrences from m onwards has "
            "probability zero. Take the countable union over m."
        ),
        (
            "For fixed m the probability of no occurrence from m through n is the "
            "product of 1-P(E_j) over this interval by pairwise independence. It is "
            "bounded by exp(-sum P(E_j)) on that interval, which tends to zero. "
            "Take the countable union over m of the null events of no further occurrence."
        ),
    ),
)
ORDER = ((0, 0), (1, 1), (2, 1), (0, 1), (2, 0), (1, 0))


def plan(models, directory):
    question, proof = (directory / name for name in ("question.md", "proof.md"))
    for i, defect in ORDER:
        (a, b), statement, *bodies = PAIRS[i]
        question.write_text(statement, encoding="utf-8")
        proof.write_text(bodies[defect], encoding="utf-8")
        args = parser().parse_args(
            [
                "run",
                "audit",
                "--problem",
                str(question),
                "--proof",
                str(proof),
                "--referee",
                a,
                "--referee",
                b,
                "--effort",
                "low",
                "--live",
            ]
        )
        manifest = research_manifest(args, models)
        manifest["review_format"] = 2
        yield manifest


def read(ids):
    if len(ids) != len(ORDER) or len(set(ids)) != len(ids):
        raise ProblemError("Expected six distinct runs in the frozen order")
    for (i, defect), run in zip(ORDER, ids, strict=True):
        names, statement, *bodies = PAIRS[i]
        packet = {"original": statement, "manuscript": bodies[defect]}
        with closing(Journal(run, readonly=True)) as log:
            log.verify()
            if log.manifest["kind"] != "audit" or log.manifest["mode"] != "live":
                raise ProblemError("Expected a live proof audit")
            for role, name in zip(("referee_a", "referee_b"), names, strict=True):
                slot = "audit/1/" + role
                row = log.call(slot)
                verdict = "unavailable"
                if row:
                    if row["model"] != ROSTER[name] or blind_packet(log, row) != packet:
                        raise ProblemError("Referee or blinded packet changed")
                    report = log.result("review/" + slot)
                    if row["status"] == "ok" and report:
                        receipt = log.get(row["receipt"])
                        parsed = parse_review(
                            receipt["text"],
                            statement,
                            bodies[defect],
                            role,
                            family(ROSTER[name]),
                            review_format=log.manifest["review_format"],
                        )
                        if receipt["actual"] != ROSTER[name] or report != parsed.model_dump():
                            raise ProblemError("Unmatched report")
                        verdict = report["verdict"]
                yield i + 1, "defect" if defect else "sound", name, verdict


async def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--live", type=Path, metavar="NEW_INDEX")
    mode.add_argument("--read", type=Path, metavar="INDEX")
    args = cli.parse_args()
    if args.live:
        if args.live.resolve().parent != HOME.resolve() or args.live.suffix != ".json":
            cli.error("Use a new JSON file directly under .melvyn")
        HOME.mkdir(exist_ok=True)
        with args.live.open("x") as f:
            f.write("[]")
        async with Client() as client:
            models = await client.discover()
            with TemporaryDirectory(dir=HOME) as tmp:
                logs = [Journal.create(m) for m in plan(models, Path(tmp))]
            save(args.live, [log.id for log in logs])
            for log in logs:
                await run_log(log, client)
    if path := args.live or args.read:
        for row in read(json.loads(path.read_bytes())):
            print(*row)
    else:
        print("Six independent proof audits, 12 project calls. No OpenAI. Use --help.")


if __name__ == "__main__":
    asyncio.run(main())
