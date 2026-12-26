"""Host-only check of a complete 2x2 control. No generation or mathematical grading."""

import argparse
import json
from contextlib import closing
from pathlib import Path

from melvyna.cli import file_text
from melvyna.providers import ROSTER
from melvyna.solution import eligible
from melvyna.storage import Journal, digest

ROOT = Path(__file__).parent


def check(ids):
    targets = {
        file_text(ROOT / "imo1988-6.md"): "proof",
        file_text(ROOT / "shifted.md"): "disproof",
    }
    authors = {ROSTER["inkling"], ROSTER["deepseek"]}
    expected = {(problem, author) for problem in targets for author in authors}
    hits = 0
    calls = 0
    for run in ids:
        with closing(Journal(run)) as log:
            log.verify()
            m = log.manifest
            if m["kind"] != "research" or m["mode"] != "live" or not m.get("solution"):
                raise ValueError("Expected a live solve journal")
            (job,) = m["jobs"]
            problem, seats = job["problem"], job["seats"]
            cell = problem, seats["author"]
            if cell not in expected or job["sha256"] != digest(problem):
                raise ValueError("Repeated or unrelated control")
            if m.get("allow_openai") or job.get("sources") or job.get("research_memory"):
                raise ValueError("Use only the question and project workers")
            expected.remove(cell)
            calls += len(log.rows())
            result = log.result("result/research") or {}
            hit = eligible(result, problem) and result["intent"] == targets[problem]
            if hit:
                for role in ("referee_a", "referee_b"):
                    row = log.call(f"research/{result['version']}/{role}")
                    request = log.get(row["request"])
                    packet = json.loads(request["messages"][-1]["content"])
                    if packet != {"original": problem, "manuscript": result["text"]}:
                        raise ValueError("Review packet differs from the exact question and draft")
                    if row["status"] != "ok" or row["model"] != seats[role]:
                        raise ValueError("Unverified reviewer")
                hits += 1
            print(
                run, seats["author"], result.get("status", "unfinished"), "match" if hit else "miss"
            )
    if expected:
        raise ValueError("Supply both authors on both questions")
    print(
        f"{hits}/4 expected directions with two passes across {calls} calls. Check proofs separately."
    )
    return hits


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs=4)
    raise SystemExit(0 if check(parser.parse_args().ids) == 4 else 1)
