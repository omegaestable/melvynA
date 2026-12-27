"""Prepare a private, content-addressed proof handoff without provider access."""

import json
import re

from .council import ERDOS_200
from .credentials import ProblemError
from .frontier import packet
from .storage import HOME, digest, safe_input, save


def load_pair(key):
    if not re.fullmatch("[0-9a-f]{64}", key):
        raise ProblemError("Invalid proof packet digest")
    path = HOME / "prepared" / key / "proof.json"
    if not path.is_file():
        raise ProblemError("Missing frozen proof packet")
    value = json.loads(path.read_bytes())
    if digest(value) != key or value.get("target") != ERDOS_200:
        raise ProblemError("Changed proof packet")
    return safe_input(value)


def prepare_pair(cid):
    if not re.fullmatch("[0-9a-f]{16}", cid):
        raise ProblemError("Invalid audit ID")
    base = HOME / "audits" / cid
    hashes = json.loads((base / "verification.json").read_bytes())["audit_artifacts"]

    def read(name):
        raw = (base / name).read_bytes()
        if digest(raw) != hashes[name]:
            raise ProblemError("Audit artifact changed")
        return raw.decode()

    sources = {}
    for label, name in (("A", "A.md"), ("B", "B.md"), ("transfer", "transfer-revision.md")):
        text = read(name)
        if ERDOS_200 not in text or any(
            digest(text) not in read(f"{label}-review-{i}.md").lower() for i in (1, 2)
        ):
            raise ProblemError("Audit scope or reviewed bytes changed")
        sources[label] = text
    # Strip the historical routing line, finite verifier and follow-up commentary.
    definitions, rest = sources["B"].split("USES: ", 1)
    omitted, rest = rest.split("LEMMA early:", 1)
    proof, commentary = rest.split("FAILURE:", 1)
    selected = definitions + "LEMMA early:" + proof
    value = packet(
        ERDOS_200,
        sources["transfer"],
        "For each fixed C>1 and theta in (1/2,1), prove sum c_D A_D < 1/2 eventually "
        "uniformly over all admissible prime endpoints and B>=1. Preserve the signs.",
        "Test cancellation across late supports for B=1 first. Give a uniform inequality "
        "or an unbounded counterfamily. A restricted result must name the remaining bridge.",
        source=digest(sources["transfer"]),
        dependencies={
            label: {"argument": body, "source_sha256": digest(sources[label])}
            for label, body in (("A", sources["A"]), ("B", selected))
        },
        objections=[
            "A requires the slab unit congruent to M modulo Q.",
            "B requires all k terms rough and adequate smoothing weight along unbounded k.",
            (
                "Use the transfer revision for c_D. B uses separate coefficients and a restricted window. "
                "Recheck all inputs. Neither density nor absolute mass excludes one endpoint."
            ),
        ],
        omitted={
            "B routing and finite example": digest("USES: " + omitted),
            "B follow-up commentary": digest("FAILURE:" + commentary),
        },
    )
    key = digest(value)
    save(HOME / "prepared" / key / "proof.json", safe_input(value))
    return key
