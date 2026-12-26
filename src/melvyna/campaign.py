"""Frozen Professor-first campaigns. Benchmark selection belongs to the caller."""

import asyncio
import json
import math
import random
import time
from contextlib import closing

from .collaboration import INTEGRATE, MEMORY, SOL_BRIEF, task_coverage
from .context import request_bytes
from .council import EXTRA, SPECIALISTS, WAVES
from .credentials import ProblemError
from .domain import Blocker, hard_obstruction
from .full_replay import DIAGNOSE, RESERVE
from .overlap import SharedLanes
from .proof_packet import REVIEW, SOLVE, Candidate, Report, milestone, parse_packet
from .providers import ACTIVE, MAX_OUTPUT, PROFESSOR, ROSTER, SOL, SOL_OUTPUT
from .roles import BASE_POLICY, POLICY, PROFESSOR_BRIEF, PROFESSOR_MODE
from .scheduler import Scheduler, limits, snapshot
from .storage import Journal, digest, encode, safe_input, save, write
from .team import LENSES, NOTE
from .workflows import excerpt, family, professor_task_list

RATES = (16, 60, 4, 15)
OPENING_COST = (32000 * RATES[0] + MAX_OUTPUT * RATES[1]) / 1e6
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


def opening_request(question, research=None):
    data = {"original": question}
    if research is not None:
        data["research_memory"] = safe_input(research)
    return {
        "model": PROFESSOR,
        "reasoning": {"effort": "max"},
        "store": False,
        "stream": True,
        "max_output_tokens": MAX_OUTPUT,
        "instructions": SOLVE,
        "input": encode(data),
    }


TRACKS = {
    "": "Develop a constructive proof.",
    "challenge/": "Search for a counterexample or obstruction.",
}
TEAM_WAVES = [tuple(prefix + role for prefix in TRACKS for role in wave) for wave in WAVES]
TEAM_WAVES += [("build_postdoc", "test_postdoc"), ("postdoc_builder", "postdoc_tester")]


def assignments(author, other, *, team=False):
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
    if team:
        for role in ("bridge", "countermodel"):
            add(
                "integration/" + role,
                author,
                BRIEF
                + "\n"
                + LENSES[role]
                + NOTE
                + "\nAddress every supplied expert assignment by its exact ID.",
                prior,
            )
        prior = prior + ["integration/bridge", "integration/countermodel"]
        add(
            "integration/postdoc",
            ROSTER["kimi"],
            BRIEF + "\nRecompute both tests.\n" + INTEGRATE,
            prior,
        )
        prior = prior + ["integration/postdoc"]
        add("synthesis", author, BRIEF + "\n" + LENSES["synthesis"] + NOTE, prior)
        prior = prior + ["synthesis"]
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


def freeze(
    models,
    windows,
    cases,
    seed,
    usd,
    quota,
    prices,
    *,
    agent_timeout=600,
    opening_timeout=480,
    case_seconds=2460,
    campaign_seconds=25200,
    team=False,
    enhanced=True,
    opening_only=False,
):
    if team and not enhanced:
        raise ProblemError("Expanded teams require the new handoff protocol")
    if any(
        type(n) is not int or n <= 0 for n in (agent_timeout, case_seconds, campaign_seconds)
    ) or (
        opening_timeout is not None and (type(opening_timeout) is not int or opening_timeout <= 0)
    ):
        raise ProblemError("Expected positive time ceilings")
    if tuple(prices or ()) != RATES or FOLLOWUP != RESERVE:
        raise ProblemError("Confirm current Astra and Sol ceilings or replan before launch")
    continuation = 0 if opening_only else FOLLOWUP
    required = round(len(cases) * OPENING_COST + continuation, 8)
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
        tasks = assignments(author, other, team=team)
        if opening_only:
            tasks = {slot: task for slot, task in tasks.items() if slot.split("/")[0] == "opening"}
        req = opening_request(question)
        if not question.strip() or request_bytes(req) + 128 > 32000:
            raise ProblemError("Opening missing or oversized: " + key)
        cap = limits(len(tasks), case_seconds, MAX_OUTPUT, 300)
        cap.update(
            input=96000,
            professor_output=128000,
            draft_review_output=MAX_OUTPUT,
            parallel=4,
            author_seconds=180,
            usd=round(OPENING_COST + continuation, 8),
        )
        plans[key] = {
            "opening_protocol": 1,
            **({"evidence_protocol": 2, "expanded_team": team} if enhanced else {}),
            "kind": "research",
            "mode": "live",
            "allow_openai": True,
            "seed": seed,
            "order": list(cases),
            "campaign_seconds": campaign_seconds,
            "queues": 3,
            "opening_digest": digest(req),
            "opening_input": 32000,
            "opening_output": MAX_OUTPUT,
            "opening_seconds": opening_timeout,
            "request_seconds": agent_timeout,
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
            "professor_waves": int(not opening_only),
            "sol": {"model": SOL, "effort": "xhigh", "rates": [4, 15], "reserve": 0.984},
            "reservations": {
                "openings": round(len(cases) * OPENING_COST, 8),
                "continuation": continuation,
                "total": required,
                "cap": usd,
            },
            "project_call_quota": quota,
            "review_schema": digest([Candidate.model_json_schema(), Report.model_json_schema()]),
            "waves": [] if opening_only else [list(wave) for wave in TEAM_WAVES],
            "shared_parallel": {ROSTER["glm"]: 1, ROSTER["kimi"]: 2},
            "worker_parallel": 4 if team else 2,
            **({"model_parallel": {author: 4}} if team else {}),
            "paid_efforts": {PROFESSOR: "max", SOL: "xhigh"},
            "sol_output": SOL_OUTPUT,
        }
    # Kimi's recheck is conditional on winning the single continuation.
    # Only the owner of the shared continuation can request these checks.
    conditional = set() if opening_only else {"recheck"}
    if team and not opening_only:
        conditional.update(
            {"integration/bridge", "integration/countermodel", "integration/postdoc"}
        )
    workers = len(conditional) + sum(
        task["model"] not in (PROFESSOR, SOL) and slot not in conditional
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


def recheck(log, slot="opening", *, export=False):
    """Reparse immutable evidence, without changing a historical decision or run."""
    log.verify()
    m = log.manifest
    if not m.get("opening_protocol") or slot not in ("opening", "draft-0", "draft-1", "draft-2"):
        raise ProblemError("Expected a Professor-first opening or draft slot")
    job = m["jobs"][0]
    question = job["problem"]
    if digest(question) != job["sha256"]:
        raise ProblemError("Original question changed")
    author = m["tasks"]["analyst"]["model"]
    if author not in {ROSTER[k] for k in ACTIVE}:
        raise ProblemError("Unexpected author")
    other = next(ROSTER[k] for k in ACTIVE if ROSTER[k] != author)

    def read(key, mid, prompt):
        row = log.call(key)
        if not row or row["status"] != "ok" or row["model"] != mid:
            raise ProblemError("Missing complete receipt for " + key)
        request, receipt = log.get(row["request"]), log.get(row["receipt"])
        messages = request.get("messages")
        if messages:
            if (
                len(messages) != 2
                or messages[0] != {"role": "system", "content": prompt}
                or messages[1]["role"] != "user"
            ):
                raise ProblemError("Unexpected role packet")
            body = messages[1]["content"]
        else:
            if (
                key != "opening"
                or request.get("instructions") != prompt
                or digest(request) != m["opening_digest"]
            ):
                raise ProblemError("Unexpected opening")
            body = request["input"]
        if receipt.get("actual") != mid or not receipt["text"].strip():
            raise ProblemError("Unverified receipt")
        return body, receipt["text"]

    body, text = read(slot, PROFESSOR if slot == "opening" else author, SOLVE)
    if json.loads(body).get("original") != question:
        raise ProblemError("Different original question")
    candidate = parse_packet(Candidate, text)
    reviews = []
    for suffix, mid in (("a", other), ("b", ROSTER["glm"])):
        payload, reply = read(slot + "/referee_" + suffix, mid, REVIEW)
        if payload != encode({"original": question, "manuscript": text}):
            raise ProblemError("Reviewer saw a different packet")
        report = parse_packet(Report, reply)
        reviews.append(
            {
                "family": family(mid),
                "statement": digest(question),
                "candidate": digest(text),
                "report": report.model_dump(),
            }
        )
    result = {
        "scope": "Offline reparse only. Original record unchanged. Human and Lean checks unknown.",
        "slot": slot,
        "statement": digest(question),
        "candidate": digest(text),
        "obligations": len(candidate.obligations),
        "reports": [
            {
                "family": r["family"],
                "verdict": r["report"]["verdict"],
                "checks": len(r["report"]["checks"]),
            }
            for r in reviews
        ],
        "passes_current_gate": milestone(
            question, text, reviews, {family(author), family(ROSTER["kimi"])}
        )
        and not attributed(text),
        "original_record": log.result("reviewed"),
    }
    if export:
        root = log.path.parent.parent / "rechecks" / log.id / slot
        write(root / "reviewed-packet.txt", text)
        save(root / "reports.json", reviews)
        save(root / "check.json", result)
        lines = [
            "# Offline review reconstruction",
            "",
            result["scope"],
            "",
            f"Current operational gate **{'pass' if result['passes_current_gate'] else 'unresolved'}**",
            "",
            f"Recorded approval in the original run **{result['original_record'] or 'none'}**",
            "",
            "## Exact question",
            "",
            question,
            "",
            "## Unverified manuscript",
            "",
            candidate.manuscript,
            "",
            "## Remaining gap reported by the author",
            "",
            candidate.gap,
            "",
            "## Next test",
            "",
            candidate.test,
            "",
            "## Check each obligation",
            "",
            "[Exact reviewed bytes](reviewed-packet.txt) · [Parsed reports](reports.json) · [Hashes](check.json)",
            "",
        ]
        for key, obligation in candidate.obligations.items():
            lines += [
                "### " + key,
                "",
                obligation.statement,
                "",
                obligation.hypotheses,
                "",
                "Premises • " + (", ".join(obligation.premises) or "none listed"),
                "",
                obligation.derivation,
                "",
                obligation.locator,
                "",
            ]
            for r in reviews:
                check = r["report"]["checks"].get(key)
                lines += [
                    f"**{r['family']}** · "
                    + (check["status"] + " — " + check["reason"] if check else "missing"),
                    "",
                ]
        write(root / "index.md", "\n".join(lines))
        result["export"] = str(root / "index.md")
    return result


def attributed(text):
    return any(
        name.casefold() in text.casefold()
        for name in [*ROSTER.values(), PROFESSOR, SOL, "\\author{", "authored by"]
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
        self.enhanced = self.s.manifest.get("evidence_protocol") == 2
        self.expanded = self.s.manifest.get("expanded_team", False)
        self.brief = None
        self.coverage = {}

    def parse(self, schema, text):
        return parse_packet(schema, text) if self.enhanced else schema.model_validate_json(text)

    def evidence(self, slot):
        """Prefer entire mathematical arguments. No middle deletion inside a proof."""
        packet = {"original": self.question, "unverified": {}}
        if self.brief:
            packet["task_list"] = self.brief
        if self.coverage:
            packet["unverified_task_outcomes"] = self.coverage
        names = list(reversed(self.tasks[slot]["inputs"][1:]))
        # Preserve the latest baseline, its objections and postdoc tests before background.
        latest = next((k for k in names if k.startswith("draft-") and "/" not in k), None)

        def tier(k):
            if k.startswith("attack-") or (latest and k.split("/")[0] == latest):
                return 0
            if k.startswith("integration/") or k in {"synthesis", "wave-1", "consult", "recheck"}:
                return 1
            if "postdoc" in k or k in {"develop", "strengthen"}:
                return 2
            if k.startswith(("opening", "draft-")):
                return 3
            return 4

        omitted = {}
        for name in sorted(names, key=tier):
            text = self.notes.get(name)
            if not text or (name == "consult" and self.brief):
                continue
            packet["unverified"][name] = text
            if request_bytes(packet) > 88000:
                del packet["unverified"][name]
                omitted[name] = digest(text)
        self.log.checkpoint(
            "handoff/" + slot,
            {
                "included": {k: digest(v) for k, v in packet["unverified"].items()},
                "omitted": omitted,
                "bytes": request_bytes(packet),
                "tasks": [t["id"] for t in (self.brief or {}).get("tasks", [])],
            },
        )
        return packet

    def packet(self, slot):
        if self.enhanced:
            return self.evidence(slot)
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
            candidate = self.parse(Candidate, text)
        except ValueError:
            self.issues.append(slot + " missing or malformed")
            return False
        # A synthesis can retract an earlier disputed full claim.
        self.best = (slot, candidate)
        self.versions.append(
            f"- {slot} ({digest(text)}) | {candidate.intent} | "
            f"{candidate.best} | gap: {candidate.gap} | test: {candidate.test}"
        )
        if attributed(text):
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
                report = self.parse(Report, reply)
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
        author = ROSTER[ACTIVE[self.s.manifest["jobs"][0]["rotation"]]]
        excluded = {family(author), family(ROSTER["kimi"]), PROFESSOR, SOL}
        if milestone(self.question, text, reviews, excluded):
            self.log.checkpoint("reviewed", {"slot": slot, "sha256": digest(text)})
            return True
        return False

    async def continue_blocker(self):
        try:
            blocker = self.parse(Blocker, self.notes["postdoc"])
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
            fresh = self.parse(
                Blocker, await self.call("recheck", dict(self.packet("recheck"), obstruction=value))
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
        prior = None
        if self.enhanced:
            prior = {"question": fresh.question, "reassessment": fresh.model_dump()}
            for k in ("strengthen", "develop"):
                trial = {**prior, k: self.notes[k]}
                if request_bytes(self.s.professor_request(blocker, 128000, trial)) <= 96000:
                    prior = trial
            self.log.checkpoint("briefing/1", prior)
        answer = await self.call("consult", paid=lambda: self.s.consult(blocker, prior=prior))
        if not answer:
            return
        if self.enhanced:
            try:
                self.brief = professor_task_list(answer)
            except ProblemError:
                self.issues.append(
                    "Malformed consultation. No paid follow-up. Reconstruct locally."
                )
                return
            self.log.checkpoint("consultation/wave-1/tasks", self.brief)
        await sol("wave-1")
        if self.expanded:
            await asyncio.gather(
                self.call("integration/bridge"), self.call("integration/countermodel")
            )
            opinion = await self.call("integration/postdoc")
            self.coverage = task_coverage(self.brief["tasks"], opinion)
            missing = [t["id"] for t in self.brief["tasks"] if t["id"] not in self.coverage]
            self.log.checkpoint("integration/1", {"coverage": self.coverage, "missing": missing})
            if missing:
                self.issues.append("No unique postdoc disposition for " + ", ".join(missing))

    async def open(self):
        await self.call("opening", paid=self.s.opening)
        return await self.evaluate("opening")

    async def run(self):
        if await self.open():
            return
        for wave in self.s.manifest["waves"]:
            await asyncio.gather(*(self.call(role) for role in wave))
        await self.call("postdoc")
        await self.continue_blocker()
        if self.expanded:
            await self.call("synthesis")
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
        if self.brief:
            lines += ["## Expert assignments and unverified checks"]
            for task in self.brief["tasks"]:
                entry = self.coverage.get(task["id"])
                lines += [
                    task["id"] + " / " + task["question"],
                    task["expected_evidence"],
                    encode(entry) if entry else "Missing disposition. Remains open.",
                ]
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
            ROSTER[ACTIVE[rotation]],
            ROSTER[ACTIVE[1 - rotation]],
            team=m.get("expanded_team", False),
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
