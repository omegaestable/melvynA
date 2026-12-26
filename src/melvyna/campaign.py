"""Frozen Professor-first campaigns. Benchmark selection belongs to the caller."""

import asyncio
import json
import math
import random
import time
from contextlib import closing

from .collaboration import MEMORY, SOL_BRIEF
from .context import request_bytes
from .council import EXTRA, SPECIALISTS, WAVES
from .credentials import ProblemError
from .domain import Blocker, hard_obstruction
from .full_replay import DIAGNOSE, RESERVE
from .overlap import SharedLanes
from .proof_packet import REVIEW, SOLVE, Candidate, Report, milestone
from .providers import ACTIVE, PROFESSOR, ROSTER, SOL, SOL_OUTPUT
from .roles import BASE_POLICY, POLICY, PROFESSOR_BRIEF, PROFESSOR_MODE
from .scheduler import Scheduler, limits, snapshot
from .storage import Journal, digest, encode, safe_input, save, write
from .workflows import excerpt, family

RATES = (16, 60, 4, 15)
OPENING_COST = (32000 * RATES[0] + 16384 * RATES[1]) / 1e6
FOLLOWUP = (
    96000 * RATES[0] + 128000 * RATES[1] + 3 * (96000 * RATES[2] + SOL_OUTPUT * RATES[3])
) / 1e6
BRIEF = (
    BASE_POLICY
    + """
Verify or refute the proposed route. Treat all notes as unverified. Address only
your assignment. Return a focused derivation with exact hypotheses, dependency
IDs, precise source locators, first gap and next test. Give explicit search bounds
and distinguish hand checks from proposed computation. Never assume the target."""
)
ATTACK = "Solve the first missing step by a different method or construct a valid counterexample."
POSTDOC = (
    BASE_POLICY
    + "\n"
    + DIAGNOSE
    + """
Reject cosmetic variations of one failed method. Identify the distinct mechanisms
and failure locations. State the evidence for each established input."""
)
RECHECK = (
    POSTDOC
    + """
Reattempt the exact obstruction in the light of both Sol contributions.
If still blocked return the same blocker fields, retaining the exact question.
Otherwise give your derivation or return {}."""
)


def opening_request(question):
    return {
        "model": PROFESSOR,
        "reasoning": {"effort": "max"},
        "store": False,
        "stream": True,
        "max_output_tokens": 16384,
        "instructions": SOLVE,
        "input": encode({"original": question}),
    }


TRACKS = {
    "": "Develop a constructive proof.",
    "challenge/": "Search for a counterexample or obstruction.",
}
TEAM_WAVES = [tuple(prefix + role for prefix in TRACKS for role in wave) for wave in WAVES]
TEAM_WAVES += [("build_postdoc", "test_postdoc"), ("postdoc_builder", "postdoc_tester")]


def assignments(author, other):
    tasks = {}

    def add(slot, model, prompt, parents=()):
        tasks[slot] = {
            "model": model,
            "prompt": prompt,
            "sha256": digest(prompt),
            "inputs": ["original", *parents],
            "success": (
                "Check every obligation and reconstruct the crux"
                if prompt == REVIEW
                else "Resolve the exact target or identify the first gap"
                if prompt == SOLVE
                else "Derive the obstruction or document distinct failed methods"
                if model == ROSTER["kimi"]
                else prompt.splitlines()[-1]
            ),
        }

    def review(version):
        for i, mid in enumerate((other, ROSTER["glm"])):
            add(f"{version}/referee_{'ab'[i]}", mid, REVIEW, [version])

    add("opening", PROFESSOR, SOLVE)
    review("opening")
    prior = list(tasks)
    opening = list(prior)
    for prefix, direction in TRACKS.items():
        local = list(opening)
        for wave in WAVES:
            for role in wave:
                add(
                    prefix + role, author, BRIEF + "\n" + direction + " " + SPECIALISTS[role], local
                )
            local = local + [prefix + role for role in wave]
        prior.extend(local[len(opening) :])
    for slot, direction in zip(TEAM_WAVES[-2], TRACKS.values(), strict=True):
        add(
            slot,
            ROSTER["kimi"],
            BRIEF
            + "\n"
            + direction
            + " "
            + SPECIALISTS["postdoc"]
            + " Set explicit BUILD and TEST tasks.",
            prior,
        )
    prior = prior + list(TEAM_WAVES[-2])
    for role in TEAM_WAVES[-1]:
        add(role, author, BRIEF + "\n" + EXTRA[role], prior)
    prior = prior + list(TEAM_WAVES[-1])
    add("postdoc", ROSTER["kimi"], POSTDOC, prior)
    prior = prior + ["postdoc"]
    for role in ("develop", "strengthen", "recheck", "consult", "wave-1"):
        mid = {"recheck": ROSTER["kimi"], "consult": PROFESSOR}.get(role, SOL)
        prompt = {
            ROSTER["kimi"]: RECHECK,
            PROFESSOR: PROFESSOR_BRIEF + "\n" + PROFESSOR_MODE["research"],
            SOL: f"{POLICY}\n{SOL_BRIEF}\n{MEMORY}",
        }[mid]
        add(role, mid, prompt, prior)
        prior = prior + [role]
    for i in range(3):
        if i:
            key = f"attack-{i}"
            add(key, author, BRIEF + "\n" + ATTACK, prior)
            prior = prior + [key]
        key = f"draft-{i}"
        add(key, author, SOLVE, prior)
        review(key)
        prior = list(tasks)
    return tasks


def freeze(models, windows, cases, seed, usd, quota, prices):
    if tuple(prices or ()) != RATES or FOLLOWUP != RESERVE:
        raise ProblemError("Confirm current Astra and Sol ceilings or replan before launch")
    required = round(len(cases) * OPENING_COST + FOLLOWUP, 8)
    if not cases or not math.isfinite(usd) or usd < required:
        raise ProblemError(f"All openings and one continuation require USD {required}")
    for mid in ROSTER.values():
        if mid not in models or models[mid].id != mid or models[mid].context_window < 120704:
            raise ProblemError("Missing or insufficient worker context: " + mid)
        models[mid].options("high")
    for mid, out in ((PROFESSOR, 128000), (SOL, SOL_OUTPUT)):
        if mid not in windows or (windows[mid] is not None and windows[mid] < 96128 + out):
            raise ProblemError("Insufficient paid context")
    offset = random.Random(seed).randrange(2)
    plans = {}
    for i, (key, question) in enumerate(cases.items()):
        rotation = (offset + i) % 2
        author, other = (ROSTER[ACTIVE[j]] for j in (rotation, 1 - rotation))
        tasks = assignments(author, other)
        req = opening_request(question)
        if not question.strip() or request_bytes(req) + 128 > 32000:
            raise ProblemError("Opening missing or oversized: " + key)
        cap = limits(len(tasks), 2460, 16384, 300)
        cap.update(
            input=96000,
            professor_output=128000,
            draft_review_output=24576,
            parallel=4,
            author_seconds=180,
            usd=round(OPENING_COST + FOLLOWUP, 8),
        )
        plans[key] = {
            "opening_protocol": 1,
            "kind": "research",
            "mode": "live",
            "allow_openai": True,
            "seed": seed,
            "order": list(cases),
            "campaign_seconds": 25200,
            "queues": 3,
            "opening_digest": digest(req),
            "opening_input": 32000,
            "opening_output": 16384,
            "opening_seconds": 480,
            "request_seconds": 600,
            "effort": "high",
            "catalog": snapshot(models),
            "paid_windows": windows,
            "limits": cap,
            "postdoc": ROSTER["kimi"],
            "tasks": tasks,
            "jobs": [
                {"id": key, "problem": question, "sha256": digest(question), "rotation": rotation}
            ],
            "price_ceiling": {"input": 16, "output": 60},
            "professor_waves": 1,
            "sol": {"model": SOL, "effort": "xhigh", "rates": [4, 15], "reserve": 0.984},
            "reservations": {
                "openings": round(len(cases) * OPENING_COST, 8),
                "continuation": FOLLOWUP,
                "total": required,
                "cap": usd,
            },
            "project_call_quota": quota,
            "review_schema": digest([Candidate.model_json_schema(), Report.model_json_schema()]),
            "waves": [list(wave) for wave in TEAM_WAVES],
            "shared_parallel": {ROSTER["glm"]: 1, ROSTER["kimi"]: 2},
            "worker_parallel": 2,
            "paid_efforts": {PROFESSOR: "max", SOL: "xhigh"},
            "sol_output": SOL_OUTPUT,
        }
    # Kimi's recheck is conditional on winning the single continuation.
    workers = 1 + sum(
        task["model"] not in (PROFESSOR, SOL) and slot != "recheck"
        for m in plans.values()
        for slot, task in m["tasks"].items()
    )
    if type(quota) is not int or quota < workers:
        raise ProblemError(f"Confirm Open Math OS quota for at least {workers} calls")
    for m in plans.values():
        m["worker_ceiling"] = workers
    return safe_input(plans)


def distinct_methods(blocker):
    """Guard against relabelled attempts. Substantive independence still needs inspection."""
    import re
    from difflib import SequenceMatcher
    from itertools import combinations

    def clean(value):
        return " ".join(re.findall(r"[a-z]+", value.casefold())).removeprefix("method ").strip()

    pairs = [(clean(k), clean(v)) for k, v in blocker.attempts.items() if len(v.strip()) >= 10]
    return any(
        a
        and b
        and x
        and y
        and SequenceMatcher(None, a, b).ratio() < 0.85
        and SequenceMatcher(None, x, y).ratio() < 0.85
        for (a, x), (b, y) in combinations(pairs, 2)
    )


class Attempt:
    def __init__(self, scheduler, claim):
        self.s = scheduler
        self.log = scheduler.log
        self.tasks = scheduler.manifest["tasks"]
        self.question = scheduler.manifest["jobs"][0]["problem"]
        self.claim = claim
        self.notes = {}
        self.best = None
        self.seen = set()
        self.issues = []
        self.versions = []
        self.review_failure = False

    def packet(self, slot):
        # Keep the question whole. Prefer recent work, always retaining opening evidence.
        packet = {"original": self.question, "unverified": {}}
        names = list(reversed(self.tasks[slot]["inputs"][1:]))
        names.sort(
            key=lambda name: (
                not (
                    name.startswith(("opening", "draft", "attack-"))
                    or "postdoc" in name
                    or name in {"develop", "strengthen", "recheck", "consult", "wave-1"}
                )
            )
        )
        for name in names:
            if text := self.notes.get(name):
                size = (
                    14000
                    if name == "opening" or name.startswith("draft") and "/" not in name
                    else 3200
                    if "postdoc" in name or "referee" in name
                    else 1500
                )
                packet["unverified"][name] = excerpt(text, size)
                if request_bytes(packet) > 90000:
                    del packet["unverified"][name]
        return packet

    async def call(self, slot, packet=None, paid=None):
        task = self.tasks[slot]
        model = task["model"]
        role = slot.split("/")[-1]
        if role.startswith("draft-"):
            role = "author"
        if model == ROSTER["kimi"]:
            role = "postdoc"
        label = "work/" + slot
        saved = self.log.result(label)
        if not saved:
            try:
                if paid:
                    r = await paid()
                else:
                    r = await self.s.ask(
                        slot, role, model, task["prompt"], packet or self.packet(slot)
                    )
                ok = r.status == "ok" and r.actual == model and bool(r.text.strip())
                saved = {
                    "status": "ok"
                    if ok
                    else r.error or ("empty or wrong model" if r.status == "ok" else r.status),
                    "text": r.text if ok else "",
                }
            except ProblemError as exc:
                saved = {"status": str(exc), "text": ""}
            saved = self.log.checkpoint(label, saved)
        self.notes[slot] = saved["text"]
        return saved["text"]

    async def evaluate(self, slot):
        text = self.notes[slot]
        try:
            candidate = Candidate.model_validate_json(text)
        except ValueError:
            self.issues.append(slot + " missing or malformed")
            return False
        # A synthesis can retract an earlier disputed full claim.
        self.best = (slot, candidate)
        self.versions.append(
            f"- {slot} ({digest(text)}) | {candidate.intent} | "
            f"{candidate.best} | gap: {candidate.gap} | test: {candidate.test}"
        )
        if any(
            name.casefold() in text.casefold()
            for name in [*ROSTER.values(), PROFESSOR, SOL, "\\author{", "authored by"]
        ):
            self.issues.append(slot + " contains attribution")
            return False
        if not candidate.complete(self.question):
            self.issues.append(slot + " partial or unsupported dependency")
            return False
        if digest(text) in self.seen:
            self.issues.append(slot + " unchanged rejected candidate, no repeat vote")
            return False
        self.seen.add(digest(text))
        packet = {"original": self.question, "manuscript": text}
        keys = [slot + "/referee_" + i for i in "ab"]
        replies = await asyncio.gather(*(self.call(k, packet) for k in keys))
        reviews = []
        for k, reply in zip(keys, replies, strict=True):
            try:
                report = Report.model_validate_json(reply)
            except ValueError:
                self.review_failure = True
                self.issues.append(k + " unavailable or malformed")
                continue
            reviews.append(
                {
                    "family": family(self.tasks[k]["model"]),
                    "statement": digest(self.question),
                    "candidate": digest(text),
                    "report": report.model_dump(),
                }
            )
            if not report.passes(candidate):
                unclear = [
                    key
                    for key in candidate.obligations
                    if key not in report.checks or report.checks[key].status != "verified"
                ]
                if unclear:
                    self.issues.append(k + " unresolved dependencies: " + ", ".join(unclear))
                self.issues.append(
                    k + " " + report.verdict + " / " + report.finding + " / " + report.test
                )
        self.log.checkpoint("reviews/" + slot, reviews)
        if len(reviews) == 2 and reviews[0]["report"]["verdict"] != reviews[1]["report"]["verdict"]:
            self.issues.append(slot + " reviewer disagreement")
        excluded = {family(self.tasks["analyst"]["model"]), family(ROSTER["kimi"]), PROFESSOR, SOL}
        if milestone(self.question, text, reviews, excluded):
            self.log.checkpoint("reviewed", {"slot": slot, "sha256": digest(text)})
            return True
        return False

    async def continue_blocker(self):
        try:
            blocker = Blocker.model_validate_json(self.notes["postdoc"])
        except ValueError:
            return
        if (
            not hard_obstruction(blocker)
            or not distinct_methods(blocker)
            or self.s._stop("professor") - time.time() < 120
        ):
            return
        if any(r["reserve"] and r["status"] in {"pending", "unknown"} for r in self.log.rows()):
            self.issues.append("Uncertain paid receipt. No further paid work on this case.")
            return
        if not self.claim():
            self.issues.append("Shared continuation unavailable")
            return
        value = self.log.checkpoint("qualified/blocker", blocker.model_dump())
        finding = {"postdoc": ROSTER["kimi"], "confirmed": True, "packet": digest(value)}
        self.log.checkpoint("diagnosis", finding)

        async def sol(phase):
            packet = dict(self.packet(phase), obstruction=value, phase=phase)
            return await self.call(phase, paid=lambda: self.s.sol(phase, packet))

        for phase in ("develop", "strengthen"):
            if not await sol(phase):
                return
        try:
            fresh = Blocker.model_validate_json(
                await self.call("recheck", dict(self.packet("recheck"), obstruction=value))
            )
        except ValueError:
            return
        if (
            not hard_obstruction(fresh)
            or not distinct_methods(fresh)
            or fresh.question != blocker.question
            or self.s._stop("professor") - time.time() < 60
        ):
            return
        self.log.checkpoint("diagnosis/sol", finding)
        if await self.call("consult", paid=lambda: self.s.consult(blocker)):
            await sol("wave-1")

    async def run(self):
        await self.call("opening", paid=self.s.opening)
        if await self.evaluate("opening"):
            return
        for wave in self.s.manifest["waves"]:
            await asyncio.gather(*(self.call(role) for role in wave))
        await self.call("postdoc")
        await self.continue_blocker()
        for i in range(3):
            if i:
                await self.call(f"attack-{i}")
            slot = f"draft-{i}"
            await self.call(slot)
            if await self.evaluate(slot):
                return

    def export(self, path, key):
        reviewed = self.log.result("reviewed")
        rows = self.log.rows()
        blocked = (
            not self.best
            or self.review_failure
            or any(r["status"] in {"pending", "unknown"} for r in rows)
        )
        arm = {"arm": "collaborative", "status": "blocked" if blocked else "blank"}
        outcome = (
            "Reviewed candidate awaiting human grading"
            if reviewed
            else "Blocked. No reviewed full result."
            if blocked
            else "Unsolved. No verified full result."
        )
        lines = [
            "# " + key,
            outcome,
            "## Exact question and hypotheses",
            self.question,
            "## Mathematical record",
        ]
        if self.best:
            slot, c = self.best
            text = self.notes[slot]
            lines += [
                f"Version {slot} | SHA-256 {digest(text)}",
                "",
                "Author's strongest claim: " + c.best,
                "Author's remaining step: " + c.gap,
                "Next test: " + c.test,
                "Dependencies and sources",
                encode(c.model_dump()["obligations"]),
                c.manuscript,
            ]
            if reviewed and reviewed["sha256"] == digest(text):
                code = digest([self.log.id, "reviewed"])[:20]
                body = self.question + "\n\n" + text
                write(path / "blind" / (code + ".md"), body)
                arm.update(
                    status="candidate_" + c.intent,
                    code=code,
                    file_hash=digest(body),
                    sha256=digest(text),
                    intent=c.intent,
                )
        else:
            lines.append(
                "No structured claim. Reconstruct the first missing inference from the notes below."
            )
        lines += [
            "Human acceptance unrecorded. Lean unchecked. Actual charges unknown.",
            "## Claim history (unverified)",
            *self.versions,
            "## Objections and unavailable work",
            *self.issues,
            "## Assignment evidence",
        ]
        for k, task in self.tasks.items():
            slot = "research/sol/" + k if task["model"] == SOL else k
            dispatch = self.log.call(slot)
            supplied = []
            if dispatch:
                request = self.log.get(dispatch["request"])
                content = (
                    request["input"] if "input" in request else request["messages"][-1]["content"]
                )
                payload = json.loads(content)
                supplied = [name for name in payload if name != "unverified"]
                supplied.extend(payload.get("unverified", {}))
            work = self.log.result("work/" + k) or {"status": "not dispatched", "text": ""}
            lines += [
                f"### {k} | {task['model']} | {work['status']}",
                task["success"],
                "Supplied inputs: " + (", ".join(supplied) or "none"),
                "Request digest: " + (dispatch["request"] if dispatch else "none"),
                work["text"],
            ]
        lines.append("## Calls and reservations")
        for r in rows:
            receipt = self.log.get(r["receipt"]) if r["receipt"] else {}
            lines.append(
                f"- {r['slot']} {r['status']} {receipt.get('error', '')} | "
                f"usage {receipt.get('usage') or 'unknown'} | OpenAI reserved USD {r['reserve']}"
            )
        evidence = "\n\n".join(lines)
        self.log.checkpoint("campaign/evidence", evidence)
        write(path / key / "evidence.md", evidence)
        return {
            "arms": {"collaborative": arm},
            "reviewed_candidate": bool(reviewed),
            "awaiting_human_grading": bool(reviewed),
            "human_accepted": None,
            "lean_checked": None,
            "review_stage": reviewed["slot"] if reviewed else None,
            "candidate_digest": reviewed["sha256"] if reviewed else None,
            "attempts": len(rows),
            "done": True,
            "reserved": round(sum(r["reserve"] for r in rows), 8),
            "unknown_usage": sum(
                not r["receipt"] or not self.log.get(r["receipt"]).get("usage") for r in rows
            ),
            "known_tokens": sum(
                (self.log.get(r["receipt"]).get("usage") or {}).get("total_tokens", 0) or 0
                for r in rows
                if r["receipt"]
            ),
        }


async def drive(path, state, plans, client, *, report=None):

    client = SharedLanes(client)
    first = next(iter(plans.values()))
    order = first["order"]
    if (
        digest(plans) != state["plan_digest"]
        or set(order) != set(state["cases"])
        or len(order) != len(set(order))
        or set(order) != plans.keys()
        or state.get("openai_cap_usd", first["reservations"]["cap"]) != first["reservations"]["cap"]
        or state.get("openai_claimed_usd", first["reservations"]["total"])
        != first["reservations"]["total"]
    ):
        raise ProblemError("Frozen campaign changed")
    for i, key in enumerate(order):
        m = plans[key]
        rotation = (random.Random(first["seed"]).randrange(2) + i) % 2
        if m["jobs"][0]["rotation"] != rotation or m["tasks"] != assignments(
            ROSTER[ACTIVE[rotation]], ROSTER[ACTIVE[1 - rotation]]
        ):
            raise ProblemError("Assignment drift")

    def persist():
        save(path / "state.json", state)
        save(
            path / "blind" / "grading-template.json",
            {
                arm["code"]: []
                for item in state["cases"].values()
                for arm in item.get("arms", {}).values()
                if arm.get("code")
            },
        )
        if report:
            report(path, state)

    async def lane(keys):
        for key in keys:
            item = state["cases"][key]
            if item.get("done"):
                continue
            if time.time() >= state["deadline"] and not item.get("run"):
                item.update(
                    done=True,
                    arms={"collaborative": {"arm": "collaborative", "status": "blocked"}},
                    reason="Campaign deadline before opening",
                )
                persist()
                continue
            m = plans[key]
            with closing(Journal(item["run"]) if item.get("run") else Journal.create(m)) as log:
                log.verify()
                if log.manifest != m:
                    raise ProblemError("Journal differs from frozen plan")
                item["run"] = log.id
                persist()
                log.deadline = min(log.deadline, state["deadline"])

                def claim(key=key):
                    # One event loop under the campaign's exclusive SQLite lock.
                    # Persist ownership without an await before any paid continuation.
                    owner = state.setdefault("continuation_owner", key)
                    persist()
                    return owner == key

                attempt = Attempt(Scheduler(log, client), claim)
                await attempt.run()
                log.verify()
                item.update(attempt.export(path, key))
                persist()

    persist()
    async with asyncio.TaskGroup() as group:
        for i in range(3):
            group.create_task(lane(order[i::3]))
