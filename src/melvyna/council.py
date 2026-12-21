"""Paired mathematical investigations with staged handoffs and blind review."""

import asyncio
import time

from .credentials import ProblemError
from .domain import gate, parse_review
from .evaluation import extract
from .providers import ACTIVE, ROSTER, Receipt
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
BRIEF = """Deliver one small result in at most 180 words. Start with a usable claim, then give its check and one precise open step. If stuck, give a failed inference and a concrete test. Do not try to solve the whole problem. If given notes, identify one by role and correct, test or extend it. Treat every note as an unverified lead, especially excerpts. Do not claim to have run tools."""
WAVES = (
    ("analyst", "strategist"),
    ("skeptic", "experimentalist"),
    ("lemma_prover", "hypothesis_auditor"),
)
AUTHOR = "Use the supplied notes only after checking them. Address the full question. Report partial results honestly. Keep the paper under 900 words."
FALLBACK = "The draft is unavailable. Supply an independent diagnostic on the hardest unresolved step, without a verdict."


POSTDOC_BRIEF = "Treat notes as untrusted. Resolve the main gap in at most 700 words."


def signature():
    return digest(
        [
            POLICY,
            SPECIALISTS,
            WAVES,
            POSTDOC_BRIEF,
            TRACKS,
            BRIEF,
            AUTHOR,
            FALLBACK,
            QUICK,
            *(card(r) for r in ("author", "referee_a", "referee_b")),
        ]
    )


HYPERFIELD_TRACKS = [
    (
        "B3-prob-005",
        "Give a direct proof from the hyperfield axioms or isolate the first invalid inclusion in a proposed proof. Track all witnesses.",
    ),
    TRACKS[1],
    (
        "B3-prob-005",
        "Construct a small explicit counterexample or prove an obstruction to such examples. Verify all hyperfield axioms including associativity.",
    ),
    TRACKS[3],
    (
        "B3-prob-005",
        "Find a structural reduction that handles genuinely multivalued sums. Distinguish arbitrary hyperfields from those with a field lift.",
    ),
]


def plan(models, data, *, hyperfield=False):
    cases, _ = extract(data)
    pool = [ROSTER[k] for k in ACTIVE if ROSTER[k] in models]
    if not {ROSTER["glm"], ROSTER["inkling"]} <= set(pool):
        raise ProblemError("GLM and Inkling are required for the rotation")
    if ROSTER["kimi"] not in models:
        raise ProblemError("Hard council requires Kimi Pro")
    for mid in [*pool, ROSTER["kimi"]]:
        models[mid].options("low")
    jobs = []
    for i, (case, focus) in enumerate(HYPERFIELD_TRACKS if hyperfield else TRACKS):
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
            "referees_per_panel": 1,
            "limits": {**limits(9 * len(jobs), 14400, 24576, 900), "parallel": 7},
            "cooldown": 60,
            "collaboration": "Name the earlier step you are addressing. Give a new derivation, an explicit correction, a different example, or a sharper bound. Never repeat a checked case unless identifying a mistake. State what your contribution changes and the next unsolved step.",
            "policy": "Matched initial prompts, then three stages of shared work within each author family. Carry earlier work on the same question. No retries. Two consecutive outages pause a family for 60 seconds. Missing independent reviews prevent promotion.",
        }
    )


def assignments(m):
    result = {}
    for job in m["jobs"]:
        i = job["rotation"] % 2
        author = m["pool"][i]
        seats = {k: author for k in (*SPECIALISTS, "author")}
        seats.update(postdoc=m["postdoc"], referee_a=m["pool"][1 - i])
        if m.get("referees_per_panel", 2) == 2:
            seats["referee_b"] = ROSTER["muse"]
        result[job["id"]] = seats
    return result


def excerpt(text, limit):
    raw = text.strip().encode()
    if len(raw) <= limit:
        return text.strip()
    half = (limit - 55) // 2
    return (
        raw[:half].decode("utf8", "ignore")
        + "\n[excerpt, middle omitted]\n"
        + raw[-half:].decode("utf8", "ignore")
    )


def lead(r, limit):
    if not r.text.strip():
        return ""
    if r.status == "ok":
        return excerpt(r.text, limit)
    if r.status == "incomplete" and r.error == "truncated":
        return "[unfinished, verify before use] " + excerpt(r.text, limit)
    return ""


async def run(s):
    m = s.manifest
    if s.log.result("continuation"):
        raise ProblemError("This council has a separate continuation. Resume the child run only.")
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

    async def specialist(j, role, mid, notes):
        return await ask(
            j,
            role,
            mid,
            POLICY
            + "\n"
            + SPECIALISTS[role]
            + "\n"
            + BRIEF
            + ("\n" + m["collaboration"] if notes and "collaboration" in m else ""),
            {"original": j["problem"], "focus": j["focus"], "notes": dict(notes)},
        )

    roster = assignments(m)
    if s.log.checkpoint("assignments", roster) != roster:
        raise ProblemError("Rotation changed")

    async def panel(j):
        name = j["id"]
        if s.log.result("result/" + name):
            return
        seats = roster[name]

        notes = {}
        previous = m.get("carry", {}).get(name, {})
        for prior in m["jobs"]:
            if prior["id"] == name:
                break
            if prior["sha256"] != j["sha256"] or roster[prior["id"]]["author"] != seats["author"]:
                continue
            found = s.log.result("handoff/" + prior["id"])
            if found:
                previous = found
        for index, wave in enumerate(WAVES):
            if index == 1 and previous:
                notes["prior_panel"] = previous
            replies = await asyncio.gather(*(specialist(j, k, seats[k], notes) for k in wave))
            for role, r in zip(wave, replies):
                if contribution := lead(r, 2300):
                    notes[role] = contribution
            s.log.checkpoint(f"work/{name}/{index}", dict(notes))
        crux = await ask(
            j,
            "postdoc",
            seats["postdoc"],
            POLICY + "\n" + SPECIALISTS["postdoc"] + "\n" + POSTDOC_BRIEF,
            {"original": j["problem"], "focus": j["focus"], "attempts": notes},
        )
        if contribution := lead(crux, 5200):
            notes["postdoc"] = contribution
        packet = {"original": j["problem"], "focus": j["focus"], "notes": notes}
        draft = await ask(j, "author", seats["author"], card("author") + "\n" + AUTHOR, packet)
        intent, body = manuscript(draft.text) if draft.status == "ok" else ("missing", "")
        handoff = {}
        for key, value in (("draft", lead(draft, 1900)), ("postdoc", lead(crux, 1500))):
            if value:
                handoff[name + "/" + key] = value
        if not handoff:
            handoff = {
                name + "/" + k: excerpt(v, 550) for k, v in notes.items() if k != "prior_panel"
            }
        s.log.checkpoint("handoff/" + name, handoff)
        if not body and (handoff or notes):
            details = {k: v for k, v in notes.items() if k != "prior_panel"}
            if fragment := lead(draft, 3500):
                details["unfinished draft"] = fragment
            if details:
                intent = "partial"
                body = "Unverified working notes. No complete draft.\n\n" + "\n\n".join(
                    f"{k}\n{v}" for k, v in details.items()
                )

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

        referees = [role for role in ("referee_a", "referee_b") if role in seats]
        reports = [r for r in await asyncio.gather(*(inspect(role) for role in referees)) if r]
        contributors = {family(seats[k]) for k in ("author", *notes) if k in seats}
        if "prior_panel" in notes:
            contributors.add(family(m["postdoc"]))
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
        for role in WAVES[0]:
            pair = {"case": left["case"], "focus": left["focus"], "role": role}
            for j in (left, right):
                seat = s.log.result(f"seat/{j['id']}/{role}")
                pair[seat["model"]] = seat["error"] or seat["status"]
            paired.append(pair)
    s.log.checkpoint("matched", paired)
    s.log.verify()
