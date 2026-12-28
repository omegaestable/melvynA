"""Campaign-only paired research groups, independent pipelines and scoped reviews."""

import asyncio

from .collaboration import field
from .providers import ROSTER
from .roles import POLICY, REVIEW, card
from .storage import digest

TRACKS = {
    "development": (
        40,
        (
            (
                "Polynomial approximation",
                "Check the proposed polynomial majorant, degree and tails.",
            ),
            (
                "Fourier analysis",
                "Isolate normalization and signed shell cancellation on the interval.",
            ),
            ("Analytic number theory", "Improve the absolute weighted mass estimate uniformly."),
        ),
    ),
    "obligations": (
        20,
        (
            (
                "Combinatorial sieve",
                "Audit every support cutoff and its contribution to the bound.",
            ),
            ("Arithmetic rigidity", "Determine whether the B=1 regime permits a separate theorem."),
        ),
    ),
    "verification": (
        15,
        (
            ("Counterexamples", "Seek a counterfamily to the sharpest restricted inequality."),
            (
                "Proof verification",
                "Audit quantifiers and transfer from the restricted slice to L(N).",
            ),
        ),
    ),
    "alternatives": (
        15,
        (
            (
                "Additive combinatorics",
                "Develop a new additive obstruction for one prescribed endpoint.",
            ),
            ("Independent methods", "Derive a rigidity criterion beyond primorial divisibility."),
        ),
    ),
    "computation": (
        10,
        (
            (
                "Exact experiments",
                "Design a finite falsification test and work one example by hand.",
            ),
        ),
    ),
}

LENSES = (
    "Analyze the smallest admissible parameter and its first transition.",
    "Test whether the implied constant can be independent of the endpoint.",
    "Work at the critical scale and identify the first logarithmic loss.",
    "Prove the implication in reverse or give a counterexample to its converse.",
    "Replace averaging by an explicit hostile subset and estimate its contribution.",
    "Split the dominant and exceptional terms, bounding each separately.",
    "Find a strictly weaker hypothesis still sufficient for the next step.",
    "Test the estimate on two interacting scales with explicit constants.",
    "Identify whether a sign restriction is essential and exhibit a witness.",
    "Track floor errors through the limiting regime.",
    "Derive a finite inequality before passing to the asymptotic limit.",
    "Track dimension dependence and the need for absolute constants.",
)

CONTRIBUTION = """Focus only on the assigned obstacle. Do not repeat known reductions.
Write separate lines CLAIM:, USES: (prior IDs or none), HYPOTHESES:, DERIVATION:,
FAILURE: (weakest step), GAP: (precise remaining implication), and TEST: (next experiment).
Name any supplied assignment ID. State exactly what improved. On repetition, give REPEATS:
with the prior ID and try a stricter estimate, a counterexample or the open dependency."""

AUTHOR = """Write one anonymous self-contained manuscript after testing the supplied notes.
Start with exactly STATUS: PARTIAL unless the full original question has a complete
proof or disproof, in which case use STATUS: PROOF or STATUS: DISPROOF.
For a partial result begin the body with KIND: LEMMA, KIND: REDUCTION or KIND: COUNTEREXAMPLE.
Isolate one checkable proposition, its hypotheses, proof, failure cases and exact scope.
Separate consequences for the original question from the remaining open step.
Do not identify author, team, source models or reviewer. At most 1200 words."""

SCOPES = {
    "lemma": "Reconstruct the stated lemma under its exact hypotheses.",
    "reduction": "Check all directions claimed, parameter ranges and conditional implications.",
    "counterexample": "Verify every premise, witness and the precise conclusion it contradicts.",
    "applicability": "Check exactly what implication transfers to the original target.",
    "novelty": "Identify possible overlap, precise source checks still needed and uncertainty. "
    "Do not infer novelty from absence of citations. Return UNCERTAIN if unverified.",
}


def scope(intent, body):
    if intent != "partial":
        return "completeness"
    kind = field(body, "KIND").lower()
    return kind if kind in ("lemma", "reduction", "counterexample") else "lemma"


def review(role, kind):
    if kind == "completeness":
        return card(role)
    lens = "Independently reconstruct." if role == "referee_a" else "Act as an adversarial referee."
    return "\n".join(
        (
            POLICY,
            lens,
            SCOPES[kind],
            (
                "Assess only this standalone claim. The full conjecture may remain open. "
                "Do not penalize an explicitly limited scope. PASS requires a complete argument "
                "for the stated local claim. Do not infer correctness from agreement."
            ),
            "Give exactly these four labeled sections as plain text:\nVERDICT:"
            + REVIEW.split("\nVERDICT:", 1)[1],
        )
    )


def signature():
    return digest([CONTRIBUTION, AUTHOR, REVIEW, SCOPES, TRACKS, LENSES])


def choose(groups, index, *, proof_first=False):
    """Weighted fair queue with bounded exploration and temporary branch retirement."""

    def score(track):
        weight, entries = TRACKS[track]
        stats = [groups.get(name, {}) for name, _ in entries]
        visits = sum(s.get("visits", 0) for s in stats)
        gains = sum(s.get("advances", 0) for s in stats)
        bonus = 1 + min(0.5, gains / (2 + 2 * visits))
        return weight * bonus / (visits + 1)

    for track in sorted(TRACKS, key=score, reverse=True):
        if proof_first and track == "computation":
            continue
        options = TRACKS[track][1]
        available = [(n, q) for n, q in options if groups.get(n, {}).get("until", 0) <= index]
        if available:
            name, question = min(
                available, key=lambda pair: groups.get(pair[0], {}).get("visits", 0)
            )
            return track, name, question
    return "alternatives", *TRACKS["alternatives"][1][-1]


def configure(m, cfg, index, state):
    """Freeze one matched pair. Integer differences distribute odd-sized rotations."""
    from .council import SPECIALISTS, WAVES

    proof_first = state.get("evidence_protocol") == 1
    track, name, question = choose(state.get("groups", {}), index, proof_first=proof_first)
    offset = 2 * (index % (len(m["jobs"]) // 2))
    m["jobs"] = m["jobs"][offset : offset + 2]
    count, panels, parallel = cfg["students"], cfg["panels"], cfg["parallel"]
    start = 2 * index
    counts = [count * (i + 1) // panels - count * i // panels for i in (start, start + 1)]
    roles = [role for wave in WAVES for role in wave]
    extra = {
        f"specialist_{i + 1}": LENSES[i // len(roles) % len(LENSES)]
        + " "
        + SPECIALISTS[roles[i % len(roles)]]
        for i in range(max(counts) - 20)
    }
    diagnostics = bool(cfg.get("diagnostics"))
    for i, job in enumerate(m["jobs"]):
        job.update(
            group=name,
            rotation=index + i,
            isolated=track == "alternatives",
            team="constructive" if i == 0 else "adversarial",
            specialist_roles=(roles + list(extra))[: counts[i] - 4],
            focus=question + " " + LENSES[index % len(LENSES)],
        )
        if cfg.get("focused"):
            job["specialist_roles"] = [
                "postdoc_seed",
                "analyst",
                "skeptic" if proof_first else "experimentalist",
                "literature",
                "lemma_prover" if i == 0 else "hypothesis_auditor",
            ]
            if cfg.get("expert_protocol") == 2:
                # Each postdoc starts from the frozen question and corpus. The
                # two tests address the returned proofs, not a speculative plan.
                job["specialist_roles"] = []
                job["test_roles"] = ["postdoc_builder" if i == 0 else "postdoc_tester"]
    m.update(
        students=sum(counts),
        additional_roles=extra,
        adaptive_context=True,
        swarm={
            "signature": signature(),
            "track": track,
            "diagnostics": diagnostics,
            "index": index,
            "provider_windows": state.get("provider_windows", {}).copy(),
        },
        policy="Independent family pipelines, followed by Kimi and two blind correctness reviews.",
    )
    m["limits"].update(calls=sum(counts) + (10 if diagnostics else 6), parallel=parallel)
    if cfg.get("focused"):
        m["focused"] = True
        m["model_parallel"][ROSTER["kimi"]] = 2
        m["additional_roles"] = {
            "postdoc_seed": "Independently attack the hardest implication of the assigned test. "
            "Try a new proof, a rigorous obstruction, or a counterfamily. State the first "
            "failure and a strictly smaller, checkable subproblem. At most 450 words.",
            "experimentalist": "Numerics only. For the constructive side compare slab_controls "
            "and explain a change or invariant. For the adversarial side use "
            "literature.numerical_control to challenge an inference from the slab counts. "
            "Check a witness by arithmetic, identify a pattern or anomaly relevant to this "
            "obligation and specify a disconfirming finite test with bounds. No extrapolation. "
            "Do not claim execution or invent observations.",
        }
    for mid in m["pool"][:2]:
        m["model_parallel"][mid] = (parallel + 1) // 2


def redirect(role, notes, missing):
    """Replace a redundant or empty dependency with a specific recovery task."""
    from .theory import duplicate

    if missing:
        return {
            "unavailable": missing,
            "assignment": "Reconstruct the missing premise from definitions before testing it.",
        }
    claims = {}
    for key, note in notes.items():
        claim = field(note, "CLAIM")
        if not claim:
            continue
        match = next((k for k, old in claims.items() if duplicate(claim, old)), None)
        if match or field(note, "REPEATS"):
            return {
                "possible_overlap": [match or field(note, "REPEATS"), key],
                "assignment": (
                    "Investigate whether the two statements really differ. If equivalent, "
                    + (
                        "give a hostile example."
                        if role == "reconciler"
                        else "prove a stronger bound."
                    )
                ),
                "test": field(note, "GAP"),
            }
        claims[key] = claim


class Window:
    """Model-specific additive increase and multiplicative decrease under congestion."""

    def __init__(self, maximum, previous):
        self.maximum = maximum
        self.width = max(1, min(previous.get("width", min(8, maximum)), maximum))
        self.latency = previous.get("latency", 0)
        self.throughput = previous.get("calls_per_second", 0)
        self.start = None
        self.completed = 0
        self.good = self.active = self.peak = 0
        self.condition = asyncio.Condition()

    async def __aenter__(self):
        async with self.condition:
            await self.condition.wait_for(lambda: self.active < self.width)
            self.active += 1
            self.peak = max(self.peak, self.active)

    async def __aexit__(self, *args):
        async with self.condition:
            self.active -= 1
            self.condition.notify_all()

    def record(self, seconds, status, congested, finished=None):
        # Compare only saturated windows. Waiting for a postdoc or the next council
        # must not count as provider slowdown.
        if self.active < self.width / 2 or not finished or status != "ok":
            self.start = None
            self.completed = 0
        elif self.start is None:
            self.start = finished
        else:
            self.completed += 1
            elapsed = finished - self.start
            if elapsed >= 2 and self.completed >= self.width:
                rate = self.completed / elapsed
                congested |= rate < self.throughput * 0.65
                self.throughput = rate
                self.start, self.completed = finished, 0
        # Ignore subsecond disk/event-loop jitter from checkpointing neighboring calls.
        if congested or (self.latency and seconds > max(1.0, 3 * self.latency)):
            self.width, self.good = max(1, self.width // 2), 0
        elif status == "ok":
            self.good += 1
            if self.good >= self.width:
                self.width, self.good = min(self.maximum, self.width + 2), 0
        if status == "ok" and seconds > 0:
            self.latency = 0.8 * self.latency + 0.2 * seconds if self.latency else seconds

    def snapshot(self):
        return {
            "width": self.width,
            "latency": self.latency,
            "peak": self.peak,
            "calls_per_second": self.throughput,
        }


async def pipeline(s, job, specialist, seats, board, publish):
    """Launch independent roots now. Each child waits only for its own dependencies."""
    from .workflows import lead

    parents = {
        "skeptic": ("analyst",),
        "obstruction": ("strategist",),
        "alternative": ("analyst", "skeptic"),
        "reconciler": ("strategist", "obstruction"),
        "synthesizer": ("alternative", "reconciler"),
    }
    tasks = {}

    async def solve(role):
        notes = {}
        missing = []
        for parent in parents.get(role, ()):
            if value := lead(await tasks[parent]):
                notes[parent] = value
            else:
                missing.append(parent)
        return await specialist(
            job, role, seats[role], notes, board, redirect(role, notes, missing)
        )

    roles = job["specialist_roles"]
    await s.wait_for_specialists(job["id"], 0, seats["author"])
    async with asyncio.TaskGroup() as group:
        for role in roles:
            tasks[role] = group.create_task(solve(role))
    # Publish in frozen order to keep duplicate detection deterministic after a crash.
    for role in roles:
        publish(role, tasks[role].result())


def observe(log, state):
    """Carry group outcomes and provider windows into the next frozen plan."""
    if not (plan := log.manifest.get("swarm")):
        return
    name = log.manifest["jobs"][0]["group"]
    group = state.setdefault("groups", {}).setdefault(
        name,
        {
            "track": plan["track"],
            "visits": 0,
            "advances": 0,
            "stale": 0,
            "leaders": {},
        },
    )
    if group.get("latest") == log.id:
        return
    group["latest"] = log.id
    group["visits"] += 1
    fresh = False
    seen = group.setdefault("reviewed", [])
    for job in log.manifest["jobs"]:
        key = job["id"]
        result = log.result("result/" + key) or {}
        local = log.result("lemma/" + key) or {}
        if local.get("parent") == result.get("sha256") and local.get("standalone_pass"):
            result = local
        candidate = digest(result.get("text", ""))
        if result.get("standalone_pass") and candidate not in seen:
            fresh = True
            seen.append(candidate)
            group["advances"] += 1
        note = log.result("memory/" + key + "/postdoc") or {}
        group["leaders"][job["team"]] = {
            "owner": ROSTER["kimi"],
            "objective": job["focus"],
            "run": log.id,
            "slot": key + "/postdoc",
            "gap": note.get("gap", ""),
        }
    group["stale"] = 0 if fresh else group["stale"] + 1
    if group["stale"] >= 3:
        group["until"] = plan["index"] + 10
        group["stale"] = 0
    state["provider_windows"] = log.result("provider_windows") or {}
