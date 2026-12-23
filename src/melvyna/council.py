"""Paired mathematical investigations with staged handoffs and blind review."""

import asyncio
import time

from .credentials import ProblemError
from .domain import gate, parse_review
from .evaluation import extract
from .providers import ACTIVE, COUNCIL, PROFESSOR, REFEREE, ROSTER, Receipt
from .roles import POLICY, QUICK, card
from .scheduler import limits, snapshot, worker_messages
from .storage import digest, encode, safe_input
from .tooling import literature_search
from .workflows import excerpt, family, lead, manuscript, professor_task_list

SPECIALISTS = {
    "analyst": "Formalize the quantifiers and show one exact equivalent reduction.",
    "strategist": "Give a structural construction with a decisive test.",
    "skeptic": "Try to refute a tempting inference with a concrete example.",
    "experimentalist": "Design a small exact enumeration. Derive one example by hand.",
    "lemma_prover": "Prove the strongest useful local lemma you can justify.",
    "hypothesis_auditor": "Identify a hidden stronger assumption and test whether it is necessary.",
    "literature": "Check the relevance and exact scope of supplied source leads. If none, identify a precise theorem to look up. Do not cite unverified metadata as evidence.",
    "boundary_cases": "Isolate a degenerate endpoint that could change the conclusion. Resolve that case.",
    "constructor": "Construct an explicit family or extremal example testing the favored route.",
    "obstruction": "Locate a necessary condition missing from the proposed construction. Derive it.",
    "quantifier_auditor": "Check uniformity, parameter dependence and the order of choices in the strongest proposed lemma.",
    "alternative": "Give a genuinely different proof of a surviving intermediate claim or refute it.",
    "generalization": "Identify the weakest sufficient variant and prove the implication back to the exact target.",
    "error_auditor": "Trace the largest quantitative or logical loss and test whether it can be removed.",
    "reconciler": "Resolve a concrete disagreement between earlier contributions by a direct calculation or proof.",
    "synthesizer": "Give the postdoc a dependency-ordered proof outline, naming the first unsupported inference and a decisive test.",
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
BRIEF = """Deliver one small result in at most 110 words. Start with a usable claim, then give its check and one precise open step. If stuck, give a failed inference and a concrete test. Do not try to solve the whole problem. If given notes, identify one by role and correct, test or extend it. Treat every note as an unverified lead, especially excerpts. Do not claim to have run tools."""
WAVES = (
    ("analyst", "strategist"),
    ("skeptic", "experimentalist"),
    ("literature", "boundary_cases"),
    ("constructor", "obstruction"),
    ("lemma_prover", "hypothesis_auditor"),
    ("quantifier_auditor", "alternative"),
    ("generalization", "error_auditor"),
    ("reconciler", "synthesizer"),
)
AUTHOR = "Use the supplied notes only after checking them. Address the full question. Report partial results honestly. Keep the paper under 900 words."
FALLBACK = "The draft is unavailable. Supply an independent diagnostic on the hardest unresolved step, without a verdict."


POSTDOC_BRIEF = "Treat notes as untrusted. Resolve the main gap in at most 700 words."


ERDOS_200 = """Erdos Problem 200 (https://www.erdosproblems.com/200).
For each integer N >= 2 let L(N) be the maximum k such that integers a >= 2 and d >= 1 exist
with a, a+d, ..., a+(k-1)d all prime and a+(k-1)d <= N. Is L(N) = o(log N) as N tends
to infinity? The logarithm is natural. Prove or disprove this exact assertion. If unresolved,
distinguish proved partial results from conjectures and isolate the remaining step."""
ERDOS_QUERY = 'ti:"arithmetic progressions" AND ti:primes'
ERDOS_FOCUSES = (
    "Determine the exact forced prime divisors of d including p=k. Quantify how far local divisibility can go.",
    "Seek a uniform sieve bound for growing length. Track the dependence on dimension and distinguish rarity from nonexistence.",
    "Test possible counterexample families by bounding the least attainable endpoint for a given length. Separate admissibility from primality.",
    "Investigate primes above the progression length and the distribution of forbidden residue classes. Identify an explicit uniform covering criterion.",
    "Try a global counting argument for exceptional starting values and steps. Determine the exact error needed to exclude every candidate.",
)


def signature():
    return digest(
        [
            POLICY,
            SPECIALISTS,
            WAVES,
            POSTDOC_BRIEF,
            FOLLOWUP,
            TRACKS,
            HYPERFIELD_TRACKS,
            ERDOS_200,
            ERDOS_FOCUSES,
            ERDOS_QUERY,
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


FOLLOWUP = {
    ROSTER["deepseek"]: "Seek the sharpest sufficient inequality and justify each step.",
    ROSTER[
        "inkling"
    ]: "Stress-test the proposed inequality on extremal parameters before extending it.",
}

TASK_LENSES = (
    "Derive the main inequality with explicit constants and its exact range.",
    "Audit dimension losses and quantify every remainder after summation.",
    "Build a hostile boundary example and check the exact hypotheses.",
    "Try a different reduction. Identify the weakest estimate it needs.",
    "Combine surviving lemmas. Separate a genuine saving from an average-case claim.",
)


def professor_brief(parent):
    parent.verify()
    m = parent.manifest
    if (
        m["kind"] != "research"
        or m["mode"] != "live"
        or not m.get("allow_openai")
        or "https://www.erdosproblems.com/200" not in m["jobs"][0]["problem"]
        or not (parent.result("diagnosis") or {}).get("confirmed")
    ):
        raise ProblemError("Expected a qualified Erdos 200 consultation")
    row = parent.call("consult")
    if not row or row["role"] != "professor" or row["model"] != PROFESSOR:
        raise ProblemError("No completed Professor consultation")
    if row["status"] == "ok":
        key = row["receipt"]
        receipt = parent.get(key)
    else:
        reservation = parent.result("professor-retry-reserved")
        retry = parent.result("professor-retry-result")
        if not reservation or not retry or retry["receipt"]["status"] != "ok":
            raise ProblemError("No completed Professor consultation")
        request = parent.get(reservation["request"])
        if (
            request.get("model") != PROFESSOR
            or request.get("reasoning") != {"effort": "max"}
            or request.get("input") != parent.get(row["request"])["input"]
        ):
            raise ProblemError("Professor retry differs from the qualified obstruction")
        receipt = retry["receipt"]
        key = digest(receipt)
    if receipt.get("actual") != PROFESSOR:
        raise ProblemError("Professor identity mismatch")
    tasks = professor_task_list(receipt["text"])
    return safe_input({"parent": parent.id, "receipt": key, **tasks})


def plan(models, data=None, *, hyperfield=False, erdos=False, brief=None):
    if brief and not erdos:
        raise ProblemError("Professor tasks require --erdos-200")
    if erdos and hyperfield:
        raise ProblemError("Choose one council problem profile")
    if erdos:
        cases = {"erdos-200": ERDOS_200}
        tracks = [("erdos-200", focus) for focus in ERDOS_FOCUSES]
        if brief:
            tasks = brief["tasks"]
            tracks = []
            for i, lens in enumerate(TASK_LENSES):
                task = tasks[i % len(tasks)]
                context = (
                    "Fix 0 < ε < 1. A_k(N) counts all prime progression pairs (a,d) up to N. "
                    "The proposed bound is N²(C_ε log k / log N)^k. "
                    f"Unverified context: {brief['summary']} "
                )
                if i == 4:
                    assignment = (
                        "Compare the following proposals. Identify which hypotheses prevent a conclusion about L(N). "
                        + " ".join(item["question"] for item in tasks)
                    )
                else:
                    assignment = (
                        f"Task {task['id']}: {task['question']} Significance: {task['why_decisive']} "
                        f"Evidence sought: {task['expected_evidence']}"
                    )
                    if i and len(tasks) > 1:
                        assignment += (
                            " Background definitions from the first task: " + tasks[0]["question"]
                        )
                focus = f"{context}{lens} {assignment}"
                tracks.append(("erdos-200", focus))
    else:
        cases, _ = extract(data)
        tracks = HYPERFIELD_TRACKS if hyperfield else TRACKS
    pool = [ROSTER[k] for k in (*ACTIVE, REFEREE)]
    missing = [mid for mid in ROSTER.values() if mid not in models]
    if missing:
        raise ProblemError("Missing council model " + ", ".join(missing))
    for mid in [*pool, ROSTER["kimi"]]:
        models[mid].options("low")
    jobs = []
    for i, (case, focus) in enumerate(tracks):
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
            "kind": COUNCIL,
            **({"professor_brief": brief} if brief else {}),
            **({"arxiv_query": ERDOS_QUERY} if erdos else {}),
            "mode": "live",
            "jobs": jobs,
            "catalog": snapshot(models),
            "pool": pool,
            "roles": signature(),
            "effort": "low",
            "allow_openai": False,
            "postdoc": ROSTER["kimi"],
            "referees_per_panel": 2,
            "limits": {
                **limits((len(SPECIALISTS) + 3) * len(jobs), 14400, 24576, 900),
                "parallel": 7,
            },
            "cooldown": 60,
            "specialist_wait_seconds": 60,
            "collaboration": "Name the earlier step you are addressing. Give a new derivation, an explicit correction, a different example, or a sharper bound. Never repeat a checked case unless identifying a mistake. State what your contribution changes and the next unsolved step.",
            "policy": "Ten panels with 20 assignments each. Matched initial prompts, then seven stages of shared work within each author family. Alternate reviewer duties. Carry earlier work on the same question. No retries. Allow one wait of up to 60 seconds per panel before skipping unavailable specialists. Missing independent reviews prevent promotion.",
        }
    )


def assignments(m):
    result = {}
    for job in m["jobs"]:
        i = job["rotation"] % 2
        author = m["pool"][i]
        seats = {k: author for k in (*SPECIALISTS, "author")}
        reviewers = [m["pool"][1 - i], m["pool"][2]]
        if len(result) % 2:
            reviewers.reverse()
        seats.update(postdoc=m["postdoc"], referee_a=reviewers[0], referee_b=reviewers[1])
        result[job["id"]] = seats
    return result


def note_packet(s, system, job, key, notes):
    # Limit excerpts, never the original statement, for large multi-stage packets.
    for size in (1000, 750, 500, 300, 150):
        data = {}
        for role, text in notes.items():
            if role == "prior_panel":
                data[role] = {k: excerpt(v, min(size, 500)) for k, v in text.items()}
            else:
                data[role] = excerpt(text, 4 * size if role == "postdoc" else size)
        packet = {"original": job["problem"], "focus": job["focus"], key: data}
        if len(encode(worker_messages(system, packet)).encode()) + 128 <= s.cap["input"]:
            return packet
    raise ProblemError("Council notes exceed the available input")


async def run(s):
    m = s.manifest
    if s.log.result("continuation"):
        raise ProblemError("This council has a separate continuation. Resume the child run only.")
    if m["roles"] != signature() or any(digest(j["problem"]) != j["sha256"] for j in m["jobs"]):
        raise ProblemError("Council inputs changed")

    async def ask(j, role, mid, system, packet):
        slot = j["id"] + "/" + role
        saved = s.log.result("seat/" + slot)
        if saved:
            return Receipt.model_validate({k: saved[k] for k in ("status", "text", "error")})
        if mid not in s.models:
            r = Receipt(status="failed", error="absent")
        else:
            try:
                r = await s.ask(slot, role, mid, system, packet)
            except ProblemError as e:
                r = Receipt(status="failed", error=str(e))
        s.log.checkpoint(
            "seat/" + slot, {"model": mid, "status": r.status, "text": r.text, "error": r.error}
        )
        print(slot, mid, r.status, r.error, flush=True)
        return r

    async def specialist(j, role, mid, notes):
        system = POLICY + "\n" + SPECIALISTS[role] + "\n" + BRIEF
        if m.get("professor_brief") and notes:
            system += "\n" + FOLLOWUP[mid]
        if notes:
            system += "\n" + m["collaboration"]
        packet = note_packet(s, system, j, "notes", notes)
        if role == "literature" and search:
            packet["unverified_leads"] = [
                {
                    "url": (item.get("url") or "")[:120],
                    "title": (item.get("title") or "")[:160],
                    "abstract": excerpt(item.get("abstract") or "", 650),
                }
                for item in search["leads"]
            ]
        return await ask(j, role, mid, system, packet)

    roster = assignments(m)
    if s.log.checkpoint("assignments", roster) != roster:
        raise ProblemError("Rotation changed")

    search = s.log.result("arxiv/council")
    if m.get("arxiv_query") and not search:
        query = m["arxiv_query"]
        if query != ERDOS_QUERY or any(j["problem"] != ERDOS_200 for j in m["jobs"]):
            raise ProblemError("Unrecognized public council query")
        if s.log.deadline - s.cap["review_seconds"] <= time.time():
            raise ProblemError("Time reserve reached before council search")
        record = await asyncio.to_thread(literature_search, query)
        search = s.log.checkpoint("arxiv/council", {"query": query, **record})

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
            if not all(s.log.result(f"seat/{name}/{role}") for role in wave):
                await s.wait_for_specialists(name, index, seats["author"])
            replies = await asyncio.gather(*(specialist(j, k, seats[k], notes) for k in wave))
            for role, r in zip(wave, replies):
                if contribution := lead(r, 2300):
                    notes[role] = contribution
            s.log.checkpoint(f"work/{name}/{index}", dict(notes))
        system = POLICY + "\n" + SPECIALISTS["postdoc"] + "\n" + POSTDOC_BRIEF
        crux = await ask(
            j, "postdoc", seats["postdoc"], system, note_packet(s, system, j, "attempts", notes)
        )
        if contribution := lead(crux, 5200):
            notes["postdoc"] = contribution
        system = card("author") + "\n" + AUTHOR
        packet = note_packet(s, system, j, "notes", notes)
        draft = await ask(j, "author", seats["author"], system, packet)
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
            details = {k: excerpt(v, 850) for k, v in notes.items() if k != "prior_panel"}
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

        referees = ("referee_a", "referee_b")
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
