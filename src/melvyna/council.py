"""One hundred bounded, stateless assignments on two released questions."""

import asyncio
import time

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
    "postdoc": "Attack the mathematical crux directly. Prove a sharp sufficient lemma or construct a counterexample. Show the derivation and isolate the exact residual gap.",
}
TRACKS = [
    (
        "C4",
        "Construct an adaptive exploration. Specify the filtration and prove which cross edges retain their original conditional law. Account for shortest-path selection.",
    ),
    (
        "B3-prob-005",
        "For 1 in a + b, derive or refute membership of 1 in the hypersum of a^3, b^3 and three copies of ab. Justify each inclusion in the required direction.",
    ),
    (
        "C4",
        "Control ties between geodesics with the same endpoints. Derive a bound after sampling paths and show which multiplicity factor enters the probability.",
    ),
    (
        "B3-prob-005",
        "Try to glue intermediate hyperaddition witnesses using associativity and reversibility. Prove compatibility or exhibit an explicit obstruction satisfying the hyperfield axioms.",
    ),
    (
        "C4",
        "Derive a shortcut estimate uniform enough to survive the outer probability and choices of endpoints. Calculate the loss explicitly.",
    ),
]
BRIEF = "Stay within your assigned focus. Give a checkable derivation in at most 300 words. Mark gaps and do not claim to have run tools."
AUTHOR = "Use the supplied notes only after checking them. Address the full question. Report partial results honestly. Keep the paper under 900 words."
FALLBACK = "The draft is unavailable. Supply an independent diagnostic on the hardest unresolved step, without a verdict."


POSTDOC_BRIEF = "Treat notes as untrusted. Resolve the main gap in at most 700 words."


def signature():
    return digest(
        [
            POLICY,
            SPECIALISTS,
            POSTDOC_BRIEF,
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
    if ROSTER["kimi"] not in models:
        raise ProblemError("Hard council requires Kimi Pro")
    for mid in [*pool, ROSTER["kimi"]]:
        models[mid].options("low")
    jobs = []
    for i, (case, focus) in enumerate(TRACKS):
        for c in range(2):
            jobs.append(
                {
                    "id": f"panel{len(jobs) + 1:02}",
                    "case": case,
                    "focus": focus,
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
            "postdoc": ROSTER["kimi"],
            "limits": {**limits(100, 5400, 8192, 600), "parallel": 7},
            "cooldown": 60,
            "policy": "Five matched pairs. Two concurrent calls per family, one for Muse. Two consecutive outages trigger a 60-second pause before a single fresh probe. No reassignment or retries. Missing independent reviews prevent promotion.",
        }
    )


def assignments(m):
    result = {}
    for job in m["jobs"]:
        i = job["rotation"] % 2
        author = m["pool"][i]
        seats = {k: author for k in (*SPECIALISTS, "author")}
        seats.update(postdoc=m["postdoc"], referee_a=m["pool"][1 - i], referee_b=ROSTER["muse"])
        result[job["id"]] = seats
    return result


async def run(s):
    m = s.manifest
    if m["roles"] != signature() or any(digest(j["problem"]) != j["sha256"] for j in m["jobs"]):
        raise ProblemError("Council inputs changed")

    lanes = {mid: asyncio.Semaphore(1 if mid == ROSTER["muse"] else 2) for mid in ROSTER.values()}
    failures = dict.fromkeys(lanes, 0)

    retry_at = dict.fromkeys(lanes, 0.0)
    probes = {mid: asyncio.Lock() for mid in lanes}

    def observe(mid, error, finished):
        outage = error in (
            "http_502",
            "http_503",
            "http_504",
            "service_busy",
            "timeout",
            "transport",
        ) or error.startswith("unavailable_")
        failures[mid] = failures[mid] + 1 if outage else 0
        retry_at[mid] = finished + m["cooldown"] if failures[mid] >= 2 else 0.0

    previous = sorted((r for r in s.log.rows() if r["receipt"]), key=lambda r: r["finished"])
    for row in previous:
        observe(row["model"], s.log.get(row["receipt"])["error"], row["finished"])
    reserved = {r["slot"] for r in s.log.rows()}

    async def ask(j, role, mid, system, packet):
        async with lanes[mid]:
            if failures[mid] >= 2:
                async with probes[mid]:
                    return await dispatch(j, role, mid, system, packet)
            return await dispatch(j, role, mid, system, packet)

    async def dispatch(j, role, mid, system, packet):
        slot = j["id"] + "/" + role
        saved = s.log.result("seat/" + slot)
        if saved:
            return Receipt.model_validate({k: saved[k] for k in ("status", "text", "error")})
        elif slot not in reserved and (mid not in s.models or time.time() < retry_at[mid]):
            r = Receipt(status="failed", error="absent" if mid not in s.models else "paused")
        else:
            try:
                r = await s.ask(slot, role, mid, system, packet)
            except ProblemError as e:
                r = Receipt(status="failed", error=str(e))
            if slot not in reserved:
                observe(mid, r.error, time.time())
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

    roster = assignments(m)
    if s.log.checkpoint("assignments", roster) != roster:
        raise ProblemError("Rotation changed")

    async def panel(j):
        name = j["id"]
        if s.log.result("result/" + name):
            return
        seats = roster[name]

        roles = [k for k in SPECIALISTS if k != "postdoc"]
        replies = await asyncio.gather(*(specialist(j, k, seats[k]) for k in roles))
        notes = {}
        for role, r in zip(roles, replies):
            if r.status == "ok" and len(r.text.encode()) <= 3500:
                notes[role] = r.text
        crux = await ask(
            j,
            "postdoc",
            seats["postdoc"],
            POLICY + "\n" + SPECIALISTS["postdoc"] + "\n" + POSTDOC_BRIEF,
            {"original": j["problem"], "focus": j["focus"], "attempts": notes},
        )
        if crux.status == "ok" and len(crux.text.encode()) <= 7500:
            notes["postdoc"] = crux.text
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

    for i in range(0, len(m["jobs"]), 2):
        await asyncio.gather(*(panel(j) for j in m["jobs"][i : i + 2]))
    paired = []
    for left, right in zip(m["jobs"][::2], m["jobs"][1::2]):
        for role in SPECIALISTS:
            if role == "postdoc":
                continue
            pair = {"case": left["case"], "focus": left["focus"], "role": role}
            for j in (left, right):
                seat = s.log.result(f"seat/{j['id']}/{role}")
                pair[seat["model"]] = seat["error"] or seat["status"]
            paired.append(pair)
    s.log.checkpoint("matched", paired)
    s.log.verify()
