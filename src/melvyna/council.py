"""Paired mathematical investigations with staged handoffs and blind review."""

import asyncio
import time

from .collaboration import MEMORY, Board
from .context import request_bytes, worker_limit
from .credentials import ProblemError
from .domain import gate, parse_review
from .evaluation import extract
from .providers import ACTIVE, COUNCIL, PROFESSOR, REFEREE, ROSTER, Receipt
from .roles import EXTRACT, POLICY, QUICK, card
from .scheduler import limits, snapshot, worker_messages, worker_request
from .storage import digest, encode, safe_input
from .tooling import literature_search
from .workflows import (
    excerpt,
    family,
    finish,
    latest_assessment,
    lead,
    manuscript,
    professor_task_list,
    review_lemma,
)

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


POSTDOC_BRIEF = EXTRACT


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


EXTRA = {
    "independent_check": "Independently audit the hardest surviving lemma. Spell out the exact premises of the last inference and check they still hold after earlier steps.",
    "postdoc_builder": "Take the postdoc BUILD task. Supply a new derivation with witnesses or prove a weaker sufficient statement. If the note is missing, repair the first specific gap.",
    "postdoc_tester": "Challenge the postdoc TEST and KEEP claims. Try to invalidate the crucial inference with an explicit computation. Preserve any correct restricted result.",
}
FRESH = [
    "Analyze repeated equal inputs and their perturbations. Establish an exact sufficient condition on binary sums for extension to distinct inputs.",
    "Try a direct proof by designing an explicit order of binary additions. Record all intermediate values that must coexist and justify every choice.",
    "Design a small multiplication group and addition table that could violate the implication. Derive associativity constraints and check actual triples before claiming success.",
    "Study maps between hyperfields. Identify a precise lifting condition under which the implication descends, then test how that condition can fail.",
    "Translate the desired membership into intersections using reversibility. Seek a cardinality or symmetry obstruction and determine its exact scope.",
]


def signature(expanded=False):
    if expanded:
        return digest([signature(), EXTRA, FRESH])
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
            MEMORY,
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
    for wave in range(m.get("professor_waves", 1), 1, -1):
        later = parent.call(f"consult/wave-{wave}")
        if later and later["status"] == "ok" and parent.result(f"consultation/wave-{wave}/tasks"):
            row = later
            break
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


def plan(models, data=None, *, hyperfield=False, erdos=False, brief=None, expanded=False):
    if expanded and not (hyperfield or erdos):
        raise ProblemError("Use --hyperfield or --erdos-200 with --students-200")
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
                if "feedback" in brief:
                    context += "Unverified feedback " + encode(brief["feedback"]) + " "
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
        if expanded:
            tracks = [("B3-prob-005", focus) for focus in FRESH]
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
            "roles": signature(expanded),
            **(
                {"students": 200, "model_parallel": {pool[0]: 4, pool[1]: 4, ROSTER["kimi"]: 3}}
                if expanded
                else {}
            ),
            "effort": "low",
            "allow_openai": False,
            "postdoc": ROSTER["kimi"],
            "referees_per_panel": 2,
            "limits": {
                **limits(
                    (len(SPECIALISTS) + 3 + (len(EXTRA) if expanded else 0)) * len(jobs),
                    14400,
                    128000,
                    900,
                ),
                "parallel": 12 if expanded else 7,
            },
            "cooldown": 60,
            "specialist_wait_seconds": 60,
            "collaboration": "Name the earlier step you are addressing. Give a new derivation, an explicit correction, a different example, or a sharper bound. Never repeat a checked case unless identifying a mistake. State what your contribution changes and the next unsolved step.",
            "policy": "Ten panels share complete findings within each author family after matched openings. Each has 19 specialists and one author. Five matched focuses. Each panel also has one Kimi postdoc and two blind reviews. No retries or live Professor calls. Any prior assignments are frozen in the manifest."
            if expanded
            else "Ten panels with 20 assignments each. Matched initial prompts, then seven stages of shared work within each author family. Alternate reviewer duties. Carry earlier work on the same question. No retries. Allow one wait of up to 60 seconds per panel before skipping unavailable specialists. Missing independent reviews prevent promotion.",
        }
    )


def assignments(m):
    result = {}
    for job in m["jobs"]:
        i = job["rotation"] % 2
        author = m["pool"][i]
        seats = {k: author for k in (*SPECIALISTS, "author")}
        if m.get("students"):
            seats.update(dict.fromkeys(EXTRA, author))
        seats.update(
            dict.fromkeys(job.get("specialist_roles", m.get("additional_roles", {})), author)
        )
        reviewers = [m["pool"][1 - i], m["pool"][2]]
        if len(result) % 2:
            reviewers.reverse()
        seats.update(postdoc=m["postdoc"], referee_a=reviewers[0], referee_b=reviewers[1])
        if m.get("focused"):
            seats["postdoc_seed"] = m["postdoc"]
        result[job["id"]] = seats
    return result


def note_packet(s, system, job, key, notes, board, role, extra=None):
    name = job["id"]
    packet = {"original": job["problem"], "focus": job["focus"], key: {}, **(extra or {})}
    if "research_memory" in job:
        packet["research_memory"] = job["research_memory"]
    if s.manifest.get("math_protocol") == 2:
        if role not in ("postdoc", "author"):
            # The follow-up pair must see the actual Kimi proof, even without card labels.
            packet[key] = {
                k: v
                for k, v in notes.items()
                if (role not in ("postdoc_builder", "postdoc_tester") or k == "postdoc")
                and not v.startswith("[unfinished, verify before use]")
            }
        return packet
    if s.manifest.get("obligation") and role in (
        "postdoc",
        "independent_check",
        "author",
        "postdoc_builder",
        "postdoc_tester",
    ):
        from .packets import compact

        cards = {k: s.log.result(f"card/{name}/{k}") for k in notes}
        packet[key] = compact({k: v for k, v in cards.items() if v})
        for k in ("postdoc", "independent_check", "postdoc_builder", "postdoc_tester"):
            if k in notes and k not in packet[key] and len(notes[k].encode()) <= 6000:
                packet[key][k] = notes[k]
        return packet

    def fits(trial):
        if s.manifest.get("adaptive_context"):
            model = s.manifest["postdoc"] if role == "postdoc" else board.author
            if model not in s.models:
                return False
            output = s.cap["output"]
            if role == "author":
                output = s.cap.get("draft_review_output", output)
            req = worker_request(s, model, system, trial, output=output)
            return request_bytes(req) <= worker_limit(s, model, output)
        return len(encode(worker_messages(system, trial)).encode()) + 128 <= s.cap["input"]

    if role in WAVES[0]:
        return packet
    prior = [k for k in board.notes if not k.startswith(name + "/")]
    recent = [name + "/" + k for k in list(notes)[-2:]]
    if role not in ("author", "postdoc") and (redirect := board.redirect(recent, role)):
        packet["reassignment"] = redirect
    # Reserve the local crux, recent tests and the latest peer derivation first.
    shared = "shared_findings" if s.manifest.get("students") else "prior_panel"

    def combine(values):
        if shared == "prior_panel":
            return {**packet, key: {**packet[key], shared: values}}
        return {**packet, shared: values}

    def include_local(keys):
        for k in keys:
            if k in notes and fits({**packet, key: {**packet[key], k: notes[k]}}):
                packet[key][k] = notes[k]

    include_local(["postdoc", *list(notes)[-2:]])
    peers = [k for k in reversed(prior) if k.endswith("/postdoc")]
    if peers:
        latest = board.select(lambda data: fits(combine(data)), priority=peers[:1], candidates=[])
        if latest:
            packet = combine(latest)
    include_local(reversed(notes))
    if prior:
        findings = board.select(lambda data: fits(combine(data)), priority=peers, candidates=prior)
        if findings:
            packet = combine(findings)
    return packet


async def run(s):
    from . import swarm

    m = s.manifest
    focused = m.get("math_protocol") == 2
    adaptive = m.get("swarm")
    if adaptive and adaptive["signature"] != swarm.signature():
        raise ProblemError("Swarm role cards changed")
    if s.log.result("continuation"):
        raise ProblemError("This council has a separate continuation. Resume the child run only.")
    expanded = bool(m.get("students"))
    if m["roles"] != signature(expanded) or any(
        digest(j["problem"]) != j["sha256"] for j in m["jobs"]
    ):
        raise ProblemError("Council inputs changed")

    boards = {}
    supplied = {}

    async def ask(j, role, mid, system, packet, *, diagnostic=None):
        slot = j["id"] + "/" + (diagnostic or role)
        if m.get("expert_protocol") and role != "author" and not m.get("closure_first"):
            from .erdos_agenda import ATTRIBUTION

            system += ATTRIBUTION
        local = packet.get("notes", packet.get("attempts", {}))
        supplied[slot] = [
            *(j["id"] + "/" + k for k in local if k != "prior_panel"),
            *local.get("prior_panel", {}),
            *packet.get("shared_findings", {}),
        ]
        if m.get("joint_research") and role in ("postdoc", "author") and not diagnostic:
            supplied[slot] = [ref for team in local.values() for ref in team]
        if "reassignment" in packet:
            s.log.checkpoint("reassignment/" + slot, packet["reassignment"])
        saved = s.log.result("seat/" + slot)
        if saved:
            if focused and (used := s.log.result("notes/" + slot)):
                supplied[slot] = used["included"]
            return Receipt.model_validate({k: saved[k] for k in ("status", "text", "error")})
        if mid not in s.models:
            r = Receipt(status="failed", error="absent")
        else:
            try:
                r = await s.ask(slot, role, mid, system, packet)
            except ProblemError as e:
                r = Receipt(status="failed", error=str(e))
        if focused and (used := s.log.result("notes/" + slot)):
            supplied[slot] = used["included"]
        s.log.checkpoint(
            "seat/" + slot, {"model": mid, "status": r.status, "text": r.text, "error": r.error}
        )
        print(slot, mid, r.status, r.error, flush=True)
        return r

    async def specialist(j, role, mid, notes, board, reassignment=None):
        task = {**SPECIALISTS, **EXTRA, **m.get("additional_roles", {})}[role]
        system = POLICY + "\n" + task + "\n" + BRIEF
        if adaptive:
            task = m.get("math_roles", {}).get(role, task)
            system = POLICY + "\n" + task + "\n" + swarm.CONTRIBUTION
            if focused:
                system += (
                    "\nUse plain field labels. Give a specific FAILURE: and TEST: with the "
                    "derivation. Keep the argument concise without dropping essential steps."
                )
            elif role not in WAVES[0]:
                system += f"\nTake the {j['team']} side. Work in at most 350 words."
        if m.get("professor_brief") and notes:
            system += "\n" + FOLLOWUP[mid]
        if notes:
            system += "\n" + m["collaboration"]
        system += (
            "\n"
            + MEMORY
            + "\nUse local role names as IDs. Follow any reassignment before repeating a known result."
        )
        if m.get("closure_first"):
            system = f"{POLICY}\n{task}\n{swarm.CONTRIBUTION}\nCite the exact borrowed step using local note IDs."
        extra = {"reassignment": reassignment} if reassignment else {}
        if role == "literature" and search:
            extra["unverified_leads"] = [
                {
                    "url": (item.get("url") or "")[:120],
                    "title": (item.get("title") or "")[:160],
                    "abstract": excerpt(item.get("abstract") or "", 650),
                }
                for item in search["leads"]
            ]
        packet = note_packet(s, system, j, "notes", notes, board, role, extra)
        if role == "postdoc_seed" and m.get("focused"):
            return await ask(j, "postdoc", mid, system, packet, diagnostic=role)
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

    joint = m.get("joint_research")
    rendezvous = asyncio.Barrier(2) if joint else None

    async def panel(j):
        name = j["id"]
        seats = roster[name]
        key = (j["sha256"], name if joint else seats["author"])
        board = boards.setdefault(key, Board(s.log, j["problem"], seats["author"]))
        notes = {}

        def publish(role, reply):
            if contribution := lead(reply):
                notes[role] = contribution
                slot = name + "/" + role
                if m.get("obligation") and reply.status == "ok":
                    from .packets import extract

                    row = s.log.call(slot)
                    if row and row["status"] == "ok":
                        s.log.checkpoint(
                            "card/" + slot, extract(reply.text, s.log.id, slot, row["receipt"])
                        )
                board.add(slot, seats[role], contribution, supplied[slot])

        if adaptive and j["specialist_roles"]:
            await swarm.pipeline(s, j, specialist, seats, board, publish)
            s.log.checkpoint(f"work/{name}/0", dict(notes))
        for index, wave in enumerate(() if adaptive else m.get("campaign_waves", WAVES)):
            if not all(s.log.result(f"seat/{name}/{role}") for role in wave):
                await s.wait_for_specialists(name, index, seats["author"])
            replies = await asyncio.gather(
                *(specialist(j, k, seats[k], notes, board) for k in wave)
            )
            for role, r in zip(wave, replies):
                publish(role, r)
            s.log.checkpoint(f"work/{name}/{index}", dict(notes))
        system = POLICY + "\n" + SPECIALISTS["postdoc"] + "\n" + POSTDOC_BRIEF + "\n" + MEMORY
        if adaptive:
            system += "\n" + swarm.CONTRIBUTION
            if m.get("obligation"):
                system += (
                    "\nUse plain labels with no Markdown. Give exactly one GAP: line. "
                    "If blocked, state a new narrower mathematical question in that line. "
                    "If solved, say so. Keep the whole handoff below 5500 UTF-8 bytes."
                )
        attempts = note_packet(s, system, j, "attempts", notes, board, "postdoc")
        if joint:
            from .packets import paired_notes, shared_cards

            if m.get("expert_protocol") != 2:
                await rendezvous.wait()
            collect = paired_notes if focused else shared_cards
            attempts["attempts"] = collect(s.log, specialists_only=True)
            system += (
                "\nUse the other team's evidence too. Resolve a conflict or extend its best lemma."
            )
            if focused:
                system = (
                    POLICY
                    + "\n"
                    + swarm.CONTRIBUTION
                    + "\n"
                    + MEMORY
                    + (
                        "\nUse both teams' evidence. Recompute the disputed inference. "
                        "Give one GAP: line for the remaining step in this test or NONE if solved. "
                        "Do not spawn unrelated questions. Supply the complete derivation. "
                    )
                    + (
                        "Build a proof of the missing implication and give the explicit loss."
                        if j["team"] == "constructive"
                        else "Break the proposed proof under its exact hypotheses and derive a repair."
                    )
                )
                if m.get("expert_protocol") == 2:
                    system = (
                        POLICY
                        + "\n"
                        + swarm.CONTRIBUTION
                        + "\n"
                        + MEMORY
                        + "\nWork independently on the assigned hard implication. "
                        "Give a self-contained DERIVATION: with hypotheses, FAILURE: with the "
                        "first quantitative loss, exactly one GAP: with a narrower open question "
                        "or NONE, and TEST: with a discriminating calculation. A known equivalence "
                        "does not count as a new argument. Aim for 6000 UTF-8 bytes."
                    )
                    if m.get("closure_first"):
                        system = (
                            f"{POLICY}\n{swarm.CONTRIBUTION}\nChoose your own argument. "
                            "Compute the exact loss in FAILURE. Give one GAP line with a narrower "
                            "question or NONE. Spend the rest on the hardest inference."
                        )
        consult = ask(
            j,
            "postdoc",
            seats["postdoc"],
            system,
            attempts,
        )
        if expanded and not joint:
            crux, check = await asyncio.gather(
                consult, specialist(j, "independent_check", seats["author"], notes, board)
            )
            publish("independent_check", check)
        else:
            crux = await consult
        publish("postdoc", crux)
        if expanded:
            roles = j.get("test_roles", ("postdoc_builder", "postdoc_tester"))
            replies = await asyncio.gather(
                *(specialist(j, role, seats["author"], notes, board) for role in roles)
            )
            for role, reply in zip(roles, replies):
                publish(role, reply)
        if m.get("full_replay"):
            return
        if joint:
            await rendezvous.wait()
            if j is not m["jobs"][0]:
                return
        system = card("author") + "\n" + AUTHOR
        if adaptive:
            system = POLICY + "\n" + swarm.AUTHOR
            if m.get("assignment") and not j.get("isolated"):
                system += (
                    "\nOnly if the manuscript directly answers the priority assignment, "
                    "include its opaque ID " + m["assignment"] + " in the body."
                )
        if m.get("solution"):
            system = m["solution"]["author"]
            if m.get("expert_protocol") == 2:
                system += (
                    f"\nInside DERIVATION write TASK {m['obligation']}: OPEN followed by "
                    "the precise mathematical reason on that same line if unsolved. "
                    "Resolve disagreement between the two tests. Preserve the strongest "
                    "valid estimate and its actual hypothesis. Identify what would break it."
                )
            if m.get("assignment") and m.get("informed") and not m.get("task_contracts"):
                system += (
                    "\nInclude assignment ID "
                    + m["assignment"]
                    + " only if you directly answer it."
                )
        packet = note_packet(s, system, j, "notes", notes, board, "author")
        if joint:
            packet["notes"] = collect(s.log)
            packet["focus"] = (
                "Resolve the original question using both teams. The assigned obligation is an intermediate step. Derive the bridge to the full conclusion or bypass that route."
            )
            if focused:
                packet["team_tests"] = {job["team"]: job["focus"] for job in m["jobs"]}
        draft = await ask(j, "author", seats["author"], system, packet)
        if draft.status == "ok":
            board.add(name + "/author", seats["author"], draft.text, supplied[name + "/author"])
        intent, body = manuscript(draft.text) if draft.status == "ok" else ("missing", "")
        handoff = {}
        for key, value in (("draft", lead(draft)), ("postdoc", lead(crux))):
            if value:
                handoff[name + "/" + key] = value
        if not handoff:
            handoff = {name + "/" + k: v for k, v in notes.items()}
        s.log.checkpoint("handoff/" + name, handoff)
        if not adaptive and not body and (handoff or notes):
            details = {k: excerpt(v, 850) for k, v in notes.items() if k != "prior_panel"}
            if fragment := lead(draft, 3500):
                details["unfinished draft"] = fragment
            if details:
                intent = "partial"
                body = "Unverified working notes. No complete draft.\n\n" + "\n\n".join(
                    f"{k}\n{v}" for k, v in details.items()
                )

        if m.get("solution"):
            if not body:
                intent = "partial"
                body = lead(draft) or encode(packet["notes"])
            contributors = {family(seats["author"]), family(m["postdoc"])}
            try:
                result = await finish(
                    s,
                    {**j, "seats": seats},
                    contributors,
                    intent,
                    body,
                    packet,
                    draft_ok=draft.status == "ok",
                )
            except ProblemError as exc:
                result = {**latest_assessment(s, name), "interruption": str(exc)}
            if m.get("lemma_review") and (
                result.get("version") == m["solution"]["versions"]
                or (
                    m.get("expert_protocol") == 2
                    and result.get("version")
                    and result.get("intent") == "partial"
                )
            ):
                if m.get("expert_protocol"):
                    from .workflows import repair_definitions

                    result = await repair_definitions(
                        s, {**j, "seats": seats}, result, contributors, packet
                    )
                else:
                    await review_lemma(s, {**j, "seats": seats}, result, contributors)
            s.log.checkpoint(
                "result/" + name, {**result, "focus": j["focus"], "notes_used": list(notes)}
            )
            return

        scope = swarm.scope(intent, body) if adaptive else "completeness"

        async def inspect(role, diagnostic=None):
            if adaptive and not body:
                # An absent manuscript cannot receive a blind verdict. Keep the full
                # working notes local, including attribution and the assignment.
                return None
            packet = {"original": j["problem"]}
            if body:
                packet["manuscript"] = body
                system = swarm.review(role, diagnostic or scope) + "\n" + QUICK
            else:
                packet["focus"] = j["focus"]
                system = (
                    POLICY
                    + "\n"
                    + FALLBACK
                    + "\n"
                    + SPECIALISTS["skeptic" if role == "referee_b" else "lemma_prover"]
                )
            r = await ask(j, role, seats[role], system, packet, diagnostic=diagnostic)
            if body and r.status == "ok":
                return parse_review(r.text, j["problem"], body, role, family(seats[role]))

        referees = ("referee_a", "referee_b")
        reports = [r for r in await asyncio.gather(*(inspect(role) for role in referees)) if r]
        diagnostics = {}
        if adaptive and adaptive["diagnostics"] and body:
            kinds = ("applicability", "novelty")
            checks = await asyncio.gather(*(inspect(r, k) for r, k in zip(referees, kinds)))
            diagnostics = {k: r.model_dump() if r else None for k, r in zip(kinds, checks)}
        contributors = {family(seats[k]) for k in ("author", *notes) if k in seats}
        if any(k.endswith("/postdoc") for k in supplied[name + "/author"]):
            contributors.add(family(m["postdoc"]))
        independent = len(reports) == 2 and len({r.family for r in reports} - contributors) == 2
        checked = gate(j["problem"], body, reports, contributors)
        passed = checked and intent in ("proof", "disproof")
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
        if adaptive:
            result.update(
                review_scope=scope,
                standalone_pass=checked and intent == "partial" and draft.status == "ok",
                diagnostics=diagnostics,
            )
        if not independent:
            result["interruption"] = "Two independent reviewer families unavailable. No promotion."
        s.log.checkpoint("result/" + name, result)

    width = 2  # Publish both matched panels before admitting the next pair.
    for i in range(0, len(m["jobs"]), width):
        await asyncio.gather(*(panel(j) for j in m["jobs"][i : i + width]))
    paired = []
    for left, right in () if joint else zip(m["jobs"][::2], m["jobs"][1::2]):
        for role in WAVES[0]:
            pair = {"case": left["case"], "focus": left["focus"], "role": role}
            for j in (left, right):
                seat = s.log.result(f"seat/{j['id']}/{role}")
                pair[seat["model"]] = seat["error"] or seat["status"]
            paired.append(pair)
    s.log.checkpoint("matched", paired)
    if adaptive:
        s.log.checkpoint(
            "provider_windows",
            {
                mid: {
                    **(s.lanes[mid].snapshot() if mid in m["pool"][:2] else {}),
                    "retry_at": s.retry_at[mid],
                    "failures": s.failures[mid],
                    "rate_limited": mid in s.rate_limited,
                }
                for mid in (*m["pool"], m["postdoc"])
            },
        )
    s.log.verify()
