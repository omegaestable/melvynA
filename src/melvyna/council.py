"""One hundred bounded, stateless assignments on two released questions."""

import asyncio

from .credentials import ProblemError
from .domain import gate, parse_review
from .evaluation import extract
from .providers import ROSTER, Receipt
from .roles import POLICY, QUICK, card
from .scheduler import limits, snapshot
from .storage import digest, safe_input
from .workflows import family, manuscript

SPECIALISTS = {
    "analyst": "Formalize the quantifiers and show one exact equivalent reduction.",
    "strategist": "Give a structural construction with a decisive test.",
    "skeptic": "Try to refute a tempting inference with a concrete example.",
    "experimentalist": "Design a small exact enumeration. Derive one example by hand.",
    "lemma_prover": "Prove the strongest useful local lemma you can justify.",
    "hypothesis_auditor": "Identify a hidden stronger assumption and test whether it is necessary.",
    "formalist": "Specify a precise formal subgoal and its dependencies. Check statement fidelity.",
}
TRACKS = {
    "C4": [
        "conditional probability and sampling",
        "local geometry of geodesics",
        "exploration and collision estimates",
        "shortcuts between paths",
        "ties and multiplicity of shortest paths",
    ],
    "B3-prob-005": [
        "normalization and exceptional cases",
        "representatives and quotient examples",
        "finite hyperaddition tables",
        "distributivity and inclusions",
        "reversibility and compatible sums",
    ],
}
BRIEF = "Stay within your assigned focus. Give a compact, independently checkable contribution of at most 220 words. Mark gaps and do not claim to have run tools."
AUTHOR = "Use the supplied notes only after checking them. Address the full question. Report partial results honestly. Keep the paper under 900 words."
FALLBACK = "The draft is unavailable. Supply an independent diagnostic on the hardest unresolved step, without a verdict."


def signature():
    return digest(
        [
            POLICY,
            SPECIALISTS,
            TRACKS,
            BRIEF,
            AUTHOR,
            FALLBACK,
            QUICK,
            *(card(r) for r in ("author", "referee_a", "referee_b")),
        ]
    )


def plan(models, data):
    cases, _ = extract(data)
    pool = [ROSTER[k] for k in ("glm", "inkling", "muse") if ROSTER[k] in models]
    if not {ROSTER["glm"], ROSTER["inkling"]} <= set(pool):
        raise ProblemError("GLM and Inkling are required for the rotation")
    for mid in pool:
        models[mid].options("low")
    jobs = []
    for i in range(5):
        for c, (case, tracks) in enumerate(TRACKS.items()):
            jobs.append(
                {
                    "id": f"panel{len(jobs) + 1:02}",
                    "case": case,
                    "focus": tracks[i],
                    "arm": f"route-{i + 1}",
                    "problem": cases[case],
                    "sha256": digest(cases[case]),
                    "rotation": i + c,
                }
            )
    return safe_input(
        {
            "kind": "council100",
            "mode": "live",
            "jobs": jobs,
            "catalog": snapshot(models),
            "pool": pool,
            "roles": signature(),
            "effort": "low",
            "allow_openai": False,
            "limits": {**limits(100, 5400, 8192, 600), "parallel": 8},
            "policy": "First specialist tests Muse if available. Exclude it after an unsuccessful first response. No retries. Two families cannot promote a manuscript.",
        }
    )


def assignments(m, with_muse):
    pool = m["pool"] if with_muse else m["pool"][:2]
    result = {}
    for job in m["jobs"]:
        i = job["rotation"]
        author = pool[(i - 1) % 3] if with_muse else pool[i % 2]
        other = [mid for mid in pool if mid != author]
        if i % 2:
            other.reverse()
        seats = {k: author for k in (*SPECIALISTS, "author")}
        seats.update(referee_a=other[0], referee_b=other[-1])
        result[job["id"]] = seats
    if len(m["pool"]) == 3:
        result["panel01"]["analyst"] = m["pool"][2]
    return result


async def run(s):
    m = s.manifest
    if m["roles"] != signature() or any(digest(j["problem"]) != j["sha256"] for j in m["jobs"]):
        raise ProblemError("Council inputs changed")

    async def ask(j, role, mid, system, packet):
        slot = j["id"] + "/" + role
        try:
            r = await s.ask(slot, role, mid, system, packet)
        except ProblemError as e:
            r = Receipt(status="failed", error=str(e))
        s.log.checkpoint(
            "seat/" + slot, {"model": mid, "status": r.status, "text": r.text, "error": r.error}
        )
        print(slot, mid, r.status, r.error, flush=True)
        return r

    async def specialist(j, role, mid):
        return await ask(
            j,
            role,
            mid,
            POLICY + "\n" + SPECIALISTS[role] + "\n" + BRIEF,
            {"original": j["problem"], "focus": j["focus"]},
        )

    first = None
    if len(m["pool"]) == 3:
        first = await specialist(m["jobs"][0], "analyst", m["pool"][2])
    roster = assignments(m, first is not None and first.status == "ok")
    if s.log.checkpoint("assignments", roster) != roster:
        raise ProblemError("Rotation changed")

    async def panel(j):
        name = j["id"]
        if s.log.result("result/" + name):
            return
        seats = roster[name]

        async def initial(role):
            if first is not None and name == "panel01" and role == "analyst":
                return first
            return await specialist(j, role, seats[role])

        replies = await asyncio.gather(*(initial(k) for k in SPECIALISTS))
        notes = {}
        for role, r in zip(SPECIALISTS, replies):
            if r.status == "ok" and len(r.text.encode()) <= 3500:
                notes[role] = r.text
        packet = {"original": j["problem"], "focus": j["focus"], "notes": notes}
        draft = await ask(j, "author", seats["author"], card("author") + "\n" + AUTHOR, packet)
        intent, body = manuscript(draft.text) if draft.status == "ok" else ("missing", "")

        async def inspect(role):
            packet = {"original": j["problem"]}
            if body:
                packet["manuscript"] = body
                system = card(role) + "\n" + QUICK
            else:
                packet["focus"] = j["focus"]
                system = (
                    POLICY
                    + "\n"
                    + FALLBACK
                    + "\n"
                    + SPECIALISTS["skeptic" if role == "referee_b" else "lemma_prover"]
                )
            r = await ask(j, role, seats[role], system, packet)
            if body and r.status == "ok":
                return parse_review(r.text, j["problem"], body, role, family(seats[role]))

        reports = [r for r in await asyncio.gather(inspect("referee_a"), inspect("referee_b")) if r]
        contributors = {family(seats[k]) for k in ("author", *notes)}
        independent = len(reports) == 2 and len({r.family for r in reports} - contributors) == 2
        passed = gate(j["problem"], body, reports, contributors) and intent in ("proof", "disproof")
        status = (
            "candidate_" + intent
            if passed
            else "blocked"
            if not body
            else "partial"
            if intent == "partial"
            else "disputed"
            if any(r.verdict in ("gap", "invalid") for r in reports)
            else "unreviewed"
        )
        result = {
            "status": status,
            "intent": intent,
            "text": body,
            "focus": j["focus"],
            "independent_pair": independent,
            "notes_used": list(notes),
            "review": [r.model_dump() for r in reports],
            "closed": passed,
        }
        if not independent:
            result["interruption"] = "Two independent reviewer families unavailable. No promotion."
        s.log.checkpoint("result/" + name, result)

    await asyncio.gather(*(panel(j) for j in m["jobs"]))
    s.log.verify()
