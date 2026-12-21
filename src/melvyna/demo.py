"""Fixed, inspectable mathematical controls. No simulated model runs on arbitrary input."""

from pathlib import Path

from .credentials import ProblemError
from .evaluation import prompt_digest
from .providers import ROSTER, Model, Receipt
from .scheduler import limits, snapshot
from .storage import digest

ROOT = Path(__file__).parent / "controls"
ORIGINAL = "3d42fa26111fb95950b0f453df39ff2609ecd2ec2606240c758135e34e3d60a0"
CONTROLS = {
    "correct": "16fdd0ce033abe28cd5e6be7cfccd145fc407ac702b65401144d50ae57d704f2",
    "flawed": "d7d38e41ae3741fac666febccd727eb4f8dca266b744c74f8cf1295ad5733f4f",
}


def demo_manifest():
    catalog = {
        mid: Model(
            id=mid,
            name=name,
            owned_by=mid.split("/")[0],
            input_modalities=["text"],
            context_window=100000,
        )
        for name, mid in ROSTER.items()
        if name in ("kimi", "inkling", "glm", "muse")
    }
    problem = (ROOT / "problem.md").read_text(encoding="utf8")
    seats = {"referee_a": ROSTER["glm"], "referee_b": ROSTER["inkling"]}
    jobs = [
        {
            "id": name,
            "case": "squares",
            "arm": "offline",
            "problem": problem,
            "sha256": digest(problem),
            "seats": seats,
            "proof": (ROOT / (name + ".md")).read_text(encoding="utf8"),
        }
        for name in ("correct", "flawed")
    ]
    if digest(problem) != ORIGINAL or any(digest(j["proof"]) != CONTROLS[j["id"]] for j in jobs):
        raise ProblemError("The scripted controls were edited. Use run audit for a new proof.")
    return {
        "kind": "audit",
        "mode": "scripted",
        "jobs": jobs,
        "roles": prompt_digest(),
        "catalog": snapshot(catalog),
        "limits": limits(4, 120, 1024, 0),
    }


class Scripted:
    """Replay authored referee forms to test the pipeline, never to grade new work."""

    async def generate(self, payload, **kwargs):
        import json

        user = json.loads(payload["messages"][-1]["content"])
        examples = demo_manifest()["jobs"]
        if user["original"] != examples[0]["problem"] or user["manuscript"] not in [
            j["proof"] for j in examples
        ]:
            raise ProblemError("Unknown demo input")
        good = user["manuscript"] == examples[0]["proof"]
        if good:
            reason = "The difference expands to the square of x minus y, which is zero exactly on the diagonal."
            alt = "Put x=y for equality. Off that diagonal the square of the nonzero real x-y is positive."
        else:
            reason = "Division by the squared difference is valid only away from the diagonal. The equality case remains open."
            alt = "At x=y=0 the ratio is 0/0. A strictly positive gap fails there, although the original inequality holds."
        first = payload["model"] == ROSTER["glm"]
        text = "VERDICT: " + ("PASS" if good else "GAP") + "\nCRUX: " + (reason if first else alt)
        text += "\nFINDING: " + (
            "NONE" if good else "Line 1, division excludes x=y. Off-diagonal positivity survives."
        )
        text += "\nTEST: " + (
            "Substitute x=y directly."
            if first
            else "Check the identity by expansion before division."
        )
        return Receipt(status="ok", text=text, actual="offline-script")
