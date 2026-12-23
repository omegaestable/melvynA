"""Isolated role packets, bounded repair and blind review."""

import asyncio
import json
import re
import time

from .collaboration import INTEGRATE, MEMORY, RECOVERY, Board, HandoffFull, field, task_coverage
from .credentials import ProblemError
from .domain import Blocker, Claim, Ledger, gate, parse_review
from .evaluation import prompt_digest
from .providers import SOL
from .roles import (
    DIAGNOSIS,
    FOLLOW_UP,
    FOLLOW_UP_BRIEF,
    POLICY,
    QUICK,
    SEARCH_PLAN,
    SYNTHESIS,
    WORKSHOP,
    WORKSHOP_DRAFT,
    card,
)
from .scheduler import worker_messages
from .storage import digest, encode
from .tooling import check_candidate, literature_search


def family(model):
    return model.split("/")[0]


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


def handoff(s, system, packet, key, notes):
    """Fit proposal excerpts to the remaining input space. Never trim the question or sources."""
    for size in (6000, 4000, 2000, 1000, 500, 200):
        trial = {**packet, key: [excerpt(note, size) for note in notes]}
        if len(encode(worker_messages(system, trial)).encode()) + 128 <= s.cap["input"]:
            return trial
    raise ProblemError("No input space for handoff. Reduce supporting material.")


def lead(r, limit=None):
    if not r.text.strip():
        return ""
    text = r.text if limit is None else excerpt(r.text, limit)
    if r.status == "ok":
        return text
    if r.status == "incomplete" and r.error == "truncated":
        return "[unfinished, verify before use] " + text
    return ""


def manuscript(text):
    line, _, body = text.strip().partition("\n")
    match = re.fullmatch(r"STATUS:\s*(PROOF|DISPROOF|PARTIAL)", line.strip())
    return (match[1].lower(), body.strip()) if match else ("unclassified", text.strip())


def professor_task_list(text, *, require_feedback=False):
    try:
        value = json.loads(text)
    except (ValueError, TypeError):
        raise ProblemError("Professor response is not the required JSON task list") from None
    summary = value.get("summary") if isinstance(value, dict) else None
    tasks = value.get("tasks") if isinstance(value, dict) else None
    if not isinstance(summary, str) or not summary.strip() or len(summary) > 2500:
        raise ProblemError("Professor response has no bounded summary")
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= 4:
        raise ProblemError("Professor response must assign 1 to 4 next-wave tasks")
    cleaned = []
    seen = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ProblemError("Professor task is malformed")
        item = {}
        for key in ("id", "question", "why_decisive", "expected_evidence"):
            part = task.get(key)
            if not isinstance(part, str) or not part.strip() or len(part) > 1500:
                raise ProblemError("Professor task is missing a bounded required field")
            item[key] = part.strip()
        if item["id"] in seen:
            raise ProblemError("Professor task IDs must be unique")
        seen.add(item["id"])
        cleaned.append(item)
    brief = {"summary": summary.strip(), "tasks": cleaned}
    if require_feedback or "feedback" in value:
        feedback = value.get("feedback")
        keys = ("retained", "failed_steps", "obstruction", "next_moves")
        if not isinstance(feedback, dict) or not all(
            isinstance(feedback.get(k), str) and feedback[k].strip() for k in keys
        ):
            raise ProblemError("Missing mathematical feedback or residual obstruction")
        brief["feedback"] = {k: feedback[k].strip() for k in keys}
    if require_feedback and (
        set(value) != set(brief)
        or set(value["feedback"]) != set(brief["feedback"])
        or any(set(task) != set(clean) for task, clean in zip(tasks, cleaned))
    ):
        raise ProblemError("Unexpected fields in feedback-only consultation")
    if "feedback" in brief and len(encode(brief).encode()) > 12000:
        raise ProblemError("Professor feedback exceeds the 12000-byte handoff limit")
    return brief


def diagnosis(receipt, ready, blocker, postdoc):
    opinion = receipt.text if receipt.status == "ok" else ""
    decision, _, reason = opinion.strip().partition("\n")
    decision = decision.strip()
    if decision in ("**BLOCKED**", "**CONTINUE**"):
        decision = decision[2:-2]
    if not ready:
        state = "incomplete_routes"
    elif not opinion:
        state = receipt.error or receipt.status
    elif decision == "CONTINUE":
        state = "continue"
    elif decision == "BLOCKED" and len(reason.strip()) >= 40:
        state = "blocked"
    else:
        state = "unclear"
    return {
        "confirmed": state == "blocked",
        "state": state,
        "packet": digest(blocker.model_dump()),
        "opinion": opinion,
        "postdoc": postdoc,
    }


async def pair(*tasks):
    results = await asyncio.gather(*tasks, return_exceptions=True)
    for r in results:
        if isinstance(r, BaseException):
            raise r
    return results


async def reviews(s, job, candidate, version, contributors):
    problem = job["problem"]
    seats = job["seats"]
    roles = tuple(role for role in ("referee_a", "referee_b") if role in seats)
    families = {family(seats[role]) for role in roles}
    if not roles or len(families) != len(roles) or families.intersection(contributors):
        raise ProblemError("Independent reviewers unavailable")
    packet = {"original": problem, "manuscript": candidate}
    if job.get("sources"):
        packet["sources"] = job["sources"]

    async def inspect(role):
        slot = f"{job['id']}/{version}/{role}"
        concise = s.manifest.get("quick") or s.manifest.get("version") == 8
        system = card(role) + ("\n" + QUICK if concise else "")
        r = await s.ask(slot, role, seats[role], system, packet)
        if r.status != "ok":
            s.log.checkpoint("missing/" + slot, {"error": r.error or r.status})
            return None
        report = parse_review(r.text, problem, candidate, role, family(seats[role]))
        s.log.checkpoint("review/" + slot, report.model_dump())
        return report

    reports = [r for r in await pair(*(inspect(role) for role in roles)) if r]
    if not reports:
        raise ProblemError("No completed independent reviews")
    return reports


async def require(s, slot, role, model, system, packet):
    r = await s.ask(slot, role, model, system, packet)
    if r.status != "ok":
        raise ProblemError(role + " failed: " + (r.error or r.status))
    return r.text


async def literature_packet(s, job):
    packet = {"original": job["problem"], "sources": job.get("sources", [])}
    if job.get("hypotheses"):
        packet["available_hypotheses"] = job["hypotheses"]
    if query := job.get("arxiv_query"):
        key = "arxiv/" + job["id"]
        record = s.log.result(key)
        if not record:
            remaining = s.log.deadline - s.cap["review_seconds"] - time.time()
            if remaining <= 0:
                raise ProblemError("Time reserve reached before literature search")
            try:
                async with asyncio.timeout(remaining):
                    search = await asyncio.to_thread(literature_search, query)
            except TimeoutError:
                search = {"status": "unavailable", "error": "timeout", "leads": []}
            record = s.log.checkpoint(key, {"query": query, **search})
        # Keep the full metadata in evidence, hand only bounded leads to the specialist.
        packet["unverified_arxiv_leads"] = []
        for lead in record["leads"]:
            item = {**lead, "abstract": (lead["abstract"] or "")[:1200]}
            trial = {**packet, "unverified_arxiv_leads": [*packet["unverified_arxiv_leads"], item]}
            if (
                len(encode(item).encode()) <= 4000
                and len(encode(worker_messages(card("literature"), trial)).encode()) + 128
                <= s.cap["input"]
            ):
                packet["unverified_arxiv_leads"].append(item)
    return packet


async def research_literature(s, job):
    key = "literature/" + job["id"]
    if prior := s.log.result(key):
        return prior
    packet = await literature_packet(s, job)
    if not packet["sources"] and not packet.get("unverified_arxiv_leads"):
        return s.log.checkpoint(key, {"status": "no_sources"})
    reply = await s.ask(
        job["id"] + "/literature",
        "literature",
        job["seats"]["literature"],
        card("literature"),
        packet,
    )
    if reply.status != "ok":
        return s.log.checkpoint(
            key, {"status": "unavailable", "error": reply.error or reply.status}
        )
    check = check_candidate("literature", job, reply.text)
    return s.log.checkpoint(key, {"status": check["status"], "check": check, "text": reply.text})


async def routine(s, job, task):
    seats = job["seats"]
    packet = {"original": job["problem"], "sources": job.get("sources", [])}
    if job.get("hypotheses"):
        packet["available_hypotheses"] = job["hypotheses"]
    if task == "literature" and job.get("arxiv_query"):
        packet = await literature_packet(s, job)
        if not packet["sources"] and not packet["unverified_arxiv_leads"]:
            raise ProblemError("No literature retrieved. Check the search record.")
    if job.get("header"):
        packet["fixed_lean_header"] = job["header"]
    output = await require(s, job["id"] + "/draft", task, seats["author"], card(task), packet)
    s.log.checkpoint("draft/" + job["id"], {"text": output})

    def inspect(version, text):
        key = f"tool/{job['id']}/{version}"
        return s.log.result(key) or s.log.checkpoint(key, check_candidate(task, job, text))

    evidence = inspect(1, output)
    # A missing runtime cannot be fixed by asking for another proof.
    if (
        task == "formalize"
        and job.get("header")
        and (
            evidence["status"] in {"failed", "rejected"}
            or evidence.get("axioms_ok") is False
            and evidence["status"] == "ok"
        )
    ):
        repair = await s.ask(
            job["id"] + "/revision",
            task,
            seats["author"],
            card(task),
            {
                **packet,
                "previous_body": output,
                "diagnostic": evidence.get("reason", evidence.get("output", ""))[:4000],
            },
        )
        if repair.status == "ok" and repair.text != output:
            output = repair.text
            s.log.checkpoint("revision/" + job["id"], {"text": output})
            evidence = inspect(2, output)
    check = await require(
        s,
        job["id"] + "/check",
        "checker",
        seats["referee_a"],
        card("checker"),
        {**packet, "artifact": output},
    )
    return {
        "status": "proposal",
        "text": output,
        "independent_check": check,
        "mechanical": evidence,
    }


async def explain_result(s, job, result):
    """The final reader can explain gaps but cannot modify or approve the candidate."""
    next_steps = [{"finding": r["finding"], "test": r["test"]} for r in result["review"]]
    packet = {
        "original": job["problem"],
        "manuscript": result["text"],
        "disposition": result["status"],
        "review_findings": next_steps,
    }
    try:
        note = await require(
            s, job["id"] + "/explain", "explain", job["seats"]["strategy"], card("explain"), packet
        )
        return {**result, "explanation": note}
    except ProblemError as exc:
        return {**result, "explanation_unavailable": str(exc)}


async def workshop(s, job, packet, routes, *, have_postdoc=False):
    """Keep each panel separate. Two students independently act on the same crux."""
    name = job["id"]
    notes = (
        list(routes)
        if have_postdoc
        else [f"{role}\n{note}" for role, note in zip(("strategy", "skeptic"), routes) if note]
    )

    async def ask(role, model, instructions):
        system = POLICY + "\n" + instructions
        reply = await s.ask(
            f"{name}/{role}",
            role,
            model,
            system,
            handoff(s, system, packet, "attempts", notes),
        )
        contribution = lead(reply, 6000)
        s.log.checkpoint(
            f"workshop/{name}/{role}",
            {
                "model": model,
                "status": reply.status,
                "error": reply.error,
                "lead": contribution,
            },
        )
        print(name, role, reply.status, reply.error, flush=True)
        return f"{role}\n{contribution}" if contribution else ""

    if not have_postdoc:
        postdoc = await ask("postdoc", s.manifest["postdoc"], WORKSHOP["postdoc"])
        if postdoc:
            notes.append(postdoc)
    replies = await pair(
        *(
            ask(role, job["seats"]["author"], WORKSHOP[role] + "\n" + WORKSHOP["exchange"])
            for role in ("build", "test")
        )
    )
    return [*notes, *(reply for reply in replies if reply)]


class Exchange:
    """Coordinate one hard obstruction. Every round ends with a fresh Kimi decision."""

    def __init__(self, s, job):
        self.s = s
        self.m = s.manifest
        self.log = s.log
        self.author = job["seats"]["author"]
        self.kimi = self.m["postdoc"]
        self.blocker = Blocker.model_validate(self.m["blocker"])
        self.base = {"original": job["problem"], "obstruction": self.m["blocker"]}
        self.board = Board(s.log, job["problem"], self.author)
        self.ready = False
        self.recent = []
        self.history = []
        parent = self.m.get("council_parent", {})
        self.latest = parent.get("task_list")
        if self.latest:
            self.base["task_list"] = self.latest
        for slot, note in parent.get("notes", {}).items():
            self.board.add(
                slot,
                self.kimi,
                note["text"],
                source={"run": parent["run"], "receipt": note["receipt"]},
            )

    def register_routes(self, routes, ready, supplied):
        self.ready = ready
        roles = ("build", "test") if self.m.get("workshop_parent") else ("strategy", "skeptic")
        for role, text in zip(roles, routes):
            slot = "research/" + role
            self.board.add(slot, self.author, text, supplied.get(role, []))
            if slot in self.board.notes:
                self.recent.append(slot)

    def worker_packet(self, system, base, *, key="attempts", required=()):
        def packet(notes):
            ordered = [k for k in self.board.notes if k in notes]
            return {**base, "note_ids": ordered, key: [notes[k] for k in ordered]}

        def fits(notes):
            return (
                len(encode(worker_messages(system, packet(notes))).encode()) + 128
                <= self.s.cap["input"]
            )

        selected = self.board.select(
            fits, required=required, priority=list(reversed(self.board.notes))
        )
        return packet(selected)

    async def assess(self, base, phase="", required=()):
        slot = "research/postdoc" + phase
        system = f"{POLICY}\n{DIAGNOSIS}\n{MEMORY}"
        if phase or base.get("task_list"):
            system += "\n" + INTEGRATE
        packet = self.worker_packet(system, base, required=required)
        reply = await self.s.ask(slot, "postdoc", self.kimi, system, packet)
        finding = self.log.checkpoint(
            "diagnosis" + phase, diagnosis(reply, self.ready, self.blocker, self.kimi)
        )
        if note := lead(reply):
            self.board.add(slot, self.kimi, note, packet["note_ids"])
            self.recent.append(slot)
        else:
            self.log.checkpoint("postdoc_error" + phase, {"error": reply.error or reply.status})
        return finding

    async def sol(self, phase, base, assignment, required):
        def packet(notes):
            return {**base, "assignment": assignment, "findings": notes}

        def fits(notes):
            return len(encode(self.s.sol_request(packet(notes))).encode()) <= self.s.cap["input"]

        notes = self.board.select(fits, required=required)
        if not fits(notes):
            raise HandoffFull("Sol assignment exceeds input allowance")
        reply = await self.s.sol(phase, packet(notes))
        slot = "research/sol/" + phase
        if reply.status != "ok":
            self.log.checkpoint("sol_error/" + phase, {"error": reply.error or reply.status})
            return False
        self.board.add(slot, SOL, reply.text, notes)
        self.recent.append(slot)
        return True

    def briefing(self, wave, cap):
        # Preserve the curated single-consultation and hints-only disclosure boundary.
        if self.m["professor_mode"] == "feedback" or (
            self.m["professor_waves"] == 1
            and not self.m.get("sol")
            and not self.m.get("council_parent")
        ):
            return None
        rounds = list(self.history)

        def packet(notes):
            return {
                "rounds": rounds,
                "findings": notes,
                "question": self.history[-1]["next_question"]
                if self.history
                else self.blocker.question,
            }

        def fits(notes):
            req = self.s.professor_request(self.blocker, cap, packet(notes))
            return len(encode(req).encode()) <= self.s.cap["input"]

        while True:
            try:
                notes = self.board.select(fits, required=self.recent)
                break
            except HandoffFull:
                if len(rounds) < 2:
                    raise
                rounds.pop(0)
        return self.log.checkpoint(f"briefing/{wave}", packet(notes))

    async def students(self, wave, base):
        async def attempt(role):
            system = "\n".join((POLICY, FOLLOW_UP[role], FOLLOW_UP_BRIEF, MEMORY))
            if "recovery_assignment" in base:
                system += "\nCarry out the recovery assignment using the latest findings. No new expert advice was received."
            packet = self.worker_packet(system, base)
            slot = f"research/professor-wave-{wave}/{role}"
            reply = await self.s.ask(slot, role, self.author, system, packet)
            return slot, packet, reply

        findings = []
        for slot, packet, reply in await pair(attempt("reconstruct"), attempt("skeptic")):
            note = lead(reply)
            if note:
                self.board.add(slot, self.author, note, packet["note_ids"])
                self.recent.append(slot)
            findings.append(
                {
                    "role": slot.split("/")[-1],
                    "status": reply.status,
                    "error": reply.error,
                    "text": note,
                }
            )
        self.log.checkpoint(f"professor-wave-{wave}/cheap-findings", {"findings": findings})
        return all(f["status"] == "ok" and f["text"] for f in findings)

    async def run(self, packet):
        try:
            return await self.coordinate(packet)
        except HandoffFull as exc:
            self.log.checkpoint("handoff_error", {"error": str(exc)})
            return self.latest

    async def coordinate(self, packet):
        assessment = await self.assess(
            {**packet, "obstruction": self.m["blocker"]}, required=self.recent
        )
        if not self.m.get("allow_openai") or not assessment["confirmed"]:
            return self.latest
        if self.latest:
            tasks = self.latest["tasks"]
            coverage = task_coverage(tasks, assessment["opinion"])
            self.log.checkpoint("inherited_task_coverage", coverage)
            if len(coverage) != len(tasks):
                return self.latest
        if self.m.get("sol"):
            self.recent = self.recent[-1:]
            for phase, assignment in (
                ("develop", "Prove or repair the missing implication identified by Kimi."),
                (
                    "strengthen",
                    "Strengthen the first Sol construction or refute it with an explicit example.",
                ),
            ):
                if not await self.sol(phase, self.base, assignment, self.recent):
                    break
            if len(self.recent) == 1:
                return self.latest
            assessment = await self.assess(
                {
                    **self.base,
                    "assignment": "Develop the Sol argument further and test its weakest step.",
                },
                "/sol",
                self.recent,
            )
            if not assessment["confirmed"] or self.log.result("sol_error/strengthen"):
                return self.latest

        for wave, cap in enumerate(self.m.get("professor_output_caps", []), 1):
            prior = self.briefing(wave, cap)
            answer = await self.s.consult(self.blocker, wave=wave, output_cap=cap, prior=prior)
            prefix = f"consultation/wave-{wave}"
            base = dict(self.base)
            recovery = answer.status != "ok"
            if recovery:
                self.log.checkpoint(
                    prefix + "/error",
                    {"status": answer.status, "error": answer.error, "output_cap": cap},
                )
                if answer.error not in (
                    "truncated",
                    "no_visible_answer",
                    "timeout",
                    "http_524",
                    "http_504",
                    "transport",
                    "interrupted_stream",
                ):
                    break
                base["recovery_assignment"] = RECOVERY[wave - 1]
                if self.latest:
                    base["task_list"] = self.latest
            else:
                try:
                    tasks = professor_task_list(
                        answer.text, require_feedback=self.m["professor_mode"] == "feedback"
                    )
                except ProblemError as exc:
                    self.log.checkpoint(
                        prefix + "/error",
                        {"status": "invalid_task_list", "error": str(exc), "output_cap": cap},
                    )
                    break
                self.log.checkpoint(prefix + "/tasks", {"output_cap": cap, **tasks})
                self.latest = base["task_list"] = tasks

            previous_kimi = self.recent[-1]
            self.recent = []
            complete = await self.students(wave, base)
            # An uncertain paid outcome stops further spending. Worker recovery still runs.
            uncertain = recovery and (
                answer.status != "incomplete"
                or answer.finish_reason == "completed"
                or answer.error not in ("truncated", "no_visible_answer")
            )
            if self.m.get("sol") and not uncertain and complete:
                complete &= await self.sol(
                    f"wave-{wave}",
                    base,
                    "Improve the latest Kimi argument using the two new student tests. Resolve the assignments.",
                    [previous_kimi, *self.recent],
                )
            finding = await self.assess(base, f"/wave-{wave}", self.recent)
            assigned = base.get("task_list", {}).get("tasks", [])
            coverage = task_coverage(assigned, finding["opinion"])
            gap = field(finding["opinion"], "GAP")
            advance = bool(
                complete
                and not uncertain
                and finding["confirmed"]
                and gap
                and len(coverage) == len(assigned)
                and gap != self.blocker.question
                and all(gap != item["next_question"] for item in self.history)
            )
            record = {
                "wave": wave,
                "origin": "worker recovery" if recovery else "Professor",
                "coverage": coverage,
                "next_question": gap,
                "advance": advance,
            }
            if recovery:
                record["assignment"] = base["recovery_assignment"]
                record["error"] = answer.error
                self.log.checkpoint(
                    f"recovery/{wave}",
                    {
                        "obstruction": self.m["blocker"],
                        "assignment": record["assignment"],
                        "next_question": gap,
                        "findings": {
                            k: self.board.notes[k]["text"] for k in [previous_kimi, *self.recent]
                        },
                        "requires_reconciliation": uncertain,
                    },
                )
            else:
                record["brief"] = tasks
            self.history.append(self.log.checkpoint(f"integration/{wave}", record))
            if not advance:
                break
        return self.latest


async def solve(s, job):
    name = job["id"]
    m = s.manifest
    is_workshop = m.get("suite") == "firstproof-workshop"
    seats = job["seats"]
    problem = job["problem"]
    if digest(problem) != job["sha256"]:
        raise ProblemError("Statement digest mismatch")
    if job["arm"].startswith("S-"):
        text = await require(
            s,
            name + "/baseline",
            "baseline",
            seats["author"],
            "",
            m["baseline"].replace("[Question]", problem),
        )
        return {"status": "one_shot", "text": text, "sha256": digest(text), "review": "unreviewed"}
    if m["kind"] not in ("pilot", "research", "audit"):
        return await routine(s, job, m["kind"])
    if m["kind"] == "audit":
        candidate = job["proof"]
        disposition = job.get("intent", "submitted")
        contributors = set(job.get("author_families", []))
    elif m.get("quick"):
        contributors = {family(seats["author"]), *job.get("author_families", [])}
        packet = {"original": problem}
        if job.get("sources"):
            packet["sources"] = job["sources"]
        text = await require(
            s, name + "/author", "author", seats["author"], card("author") + "\n" + QUICK, packet
        )
        disposition, candidate = manuscript(text)
    else:
        contributors = {family(seats[k]) for k in ("author", "strategy", "skeptic")}
        contributors.update(job.get("author_families", []))
        packet = {"original": problem}
        if job.get("sources"):
            packet["sources"] = job["sources"]
        exchange = Exchange(s, job) if m.get("blocker") else None
        if exchange and exchange.latest:
            packet["task_list"] = exchange.latest
        supplied = {}
        if m["kind"] == "research" or is_workshop:
            if "literature" in seats:
                contributors.add(family(seats["literature"]))
                study = await research_literature(s, job)
                if study.get("text") and study["status"] != "rejected":
                    packet["literature_notes"] = {
                        "transcription_check": study["status"],
                        "unverified_proposal": excerpt(study["text"], 3200),
                    }
            if parent := m.get("workshop_parent"):
                routes = [role + "\n" + parent["notes"][role]["text"] for role in ("build", "test")]
                ready = True
            else:

                async def attempt(role):
                    system = card(role)
                    if m.get("blocker"):
                        system += "\n" + MEMORY
                    if is_workshop:
                        system += "\n" + WORKSHOP["route"]
                    elif (
                        role == "strategy" and not job.get("sources") and not job.get("arxiv_query")
                    ):
                        system += "\n" + SEARCH_PLAN
                    context = packet
                    if m.get("council_parent"):
                        context = exchange.worker_packet(system, packet)
                        supplied[role] = context["note_ids"]
                    return await s.ask(name + "/" + role, role, seats[role], system, context)

                attempts = await pair(attempt("strategy"), attempt("skeptic"))
                routes = [lead(r) for r in attempts]
                ready = all(r.status == "ok" and r.text.strip() for r in attempts)
        else:
            routes = await pair(
                *(
                    require(s, name + "/" + role, role, seats[role], card(role), packet)
                    for role in ("strategy", "skeptic")
                )
            )
            ready = True
        s.log.checkpoint(
            "routes/" + name, {"routes": routes, "distinct_text": routes[0] != routes[1]}
        )
        latest_brief = None
        if is_workshop:
            contributors.add(family(m["postdoc"]))
            routes = await workshop(s, job, packet, routes)
        if m.get("blocker"):
            contributors.add(family(m["postdoc"]))
            exchange.register_routes(routes, ready, supplied)
            latest_brief = await exchange.run(packet)
            routes = [entry["text"] for entry in exchange.board.notes.values()]
        workshop_fallback = (
            m.get("workshop_parent") and latest_brief is None and not exchange.history
        )
        if workshop_fallback:
            routes = await workshop(s, job, packet, routes, have_postdoc=True)
        system = card("author")
        if m["kind"] == "research" or is_workshop:
            system += "\n" + SYNTHESIS
            if is_workshop and m["version"] == 8:
                system += "\n" + WORKSHOP_DRAFT
            context = {**packet, "task_list": latest_brief} if latest_brief else packet
            if m.get("blocker") and not workshop_fallback:
                draft_packet = exchange.worker_packet(system, context, key="proposed_routes")
            else:
                draft_packet = handoff(s, system, context, "proposed_routes", routes)
        else:
            draft_packet = {**packet, "proposed_routes": routes}
        if latest_brief:
            packet = {**packet, "task_list": latest_brief}
        draft = await s.ask(
            name + "/author",
            "author",
            seats["author"],
            system,
            draft_packet,
        )
        if draft.status == "ok" and m.get("blocker"):
            exchange.board.add(
                name + "/author", seats["author"], draft.text, draft_packet.get("note_ids", [])
            )
        if draft.status == "ok":
            disposition, candidate = manuscript(draft.text)
        elif (m["kind"] == "research" or is_workshop) and (any(routes) or lead(draft, 3200)):
            # Keep productive routes open to criticism without inventing a manuscript.
            notes = [excerpt(note, 2800) for note in routes if note]
            if fragment := lead(draft, 3200):
                notes.append(fragment)
            disposition = "partial"
            candidate = "Unverified working notes. No complete draft.\n\n" + "\n\n".join(notes)
        else:
            raise ProblemError("author failed: " + (draft.error or draft.status))

    for version in (1, 2):
        if not candidate:
            raise ProblemError("Missing manuscript")
        base = f"{name}/{version}"
        s.log.checkpoint(
            "candidate/" + base,
            {"text": candidate, "sha256": digest(candidate), "intent": disposition},
        )
        reports = await reviews(s, job, candidate, version, contributors)
        passed = gate(problem, candidate, reports, contributors)
        accepted = passed and disposition in ("proof", "disproof", "submitted")
        status = "partial" if disposition == "partial" else "disputed"
        if m["kind"] == "audit" and disposition != "partial":
            status = "double_reviewed" if accepted else "disputed"
            if len(reports) < 2 and all(r.verdict == "pass" for r in reports):
                status = "unreviewed"
        elif accepted:
            status = "candidate_" + disposition
        elif (
            disposition in ("proof", "disproof")
            and len(reports) < 2
            and all(r.verdict == "pass" for r in reports)
        ):
            status = "unreviewed"
        claim = Claim(
            id="target",
            statement=problem,
            scope="target",
            support="argument" if accepted else "conjecture",
            evidence=[digest(candidate)],
            review="double_reviewed" if accepted else "disputed",
            objections=[r.finding for r in reports if r.verdict != "pass"],
        )
        ledger = Ledger(claims={"target": claim})
        result = {
            "status": status,
            "text": candidate,
            "sha256": digest(candidate),
            "version": version,
            "review": [r.model_dump() for r in reports],
            "ledger": ledger.model_dump(),
            "intent": disposition,
            "closed": ledger.closed("target"),
        }
        if len(reports) < 2:
            missing = [
                f"{role} ({error['error']})"
                for role in ("referee_a", "referee_b")
                if (error := s.log.result(f"missing/{base}/{role}"))
            ]
            result["interruption"] = "Independent review incomplete. " + (
                ", ".join(missing) or "Only one reviewer assigned."
            )
        s.log.checkpoint("assessed/" + base, result)
        if (
            accepted
            or is_workshop
            or m["kind"] == "audit"
            or m.get("compact")
            or m.get("quick")
            or version == 2
            or disposition == "partial"
            or not any(r.verdict in ("gap", "invalid") for r in reports)
        ):
            return result
        if not s.log.call(name + "/repair") and (
            s.log.remaining() < 3 or s.log.deadline - time.time() <= s.cap["review_seconds"]
        ):
            return result
        text = await require(
            s,
            name + "/repair",
            "repair",
            seats["author"],
            card("repair"),
            {
                **packet,
                "manuscript": candidate,
                "objections": [
                    {"crux": r.crux, "finding": r.finding, "test": r.test} for r in reports
                ],
            },
        )
        new_status, repaired = manuscript(text)
        if not repaired or repaired == candidate:
            return result
        disposition, candidate = new_status, repaired


async def execute(s):
    profile = (
        "firstproof-workshop"
        if s.manifest.get("suite") == "firstproof-workshop"
        else s.manifest["kind"]
    )
    if s.manifest["roles"] != prompt_digest(
        profile, s.manifest.get("quick", False), version=s.manifest.get("version")
    ):
        raise ProblemError("Role definitions changed. Start a new run.")

    async def run_job(job):
        name = job["id"]
        label = "result/" + name
        previous = s.log.result(label)
        if (
            previous
            and previous.get("interruption") == "Professor consultation unresolved"
            and any(
                row["role"] == "professor" and row["receipt"] and row["status"] == "failed"
                for row in s.log.rows()
            )
        ):
            label = "worker-recovery/" + name
        if s.log.result(label):
            return
        try:
            result = await solve(s, job)
            if s.manifest["kind"] == "research" and not s.manifest.get("quick"):
                result = await explain_result(s, job, result)
        except ProblemError as e:
            result = s.log.result("assessed/" + name + "/1") or {"status": "blocked"}
            result = {**result, "interruption": str(e)}
            if not result.get("text"):
                prior = (
                    s.log.result("candidate/" + name + "/1")
                    or s.log.result("revision/" + name)
                    or s.log.result("draft/" + name)
                )
                if prior:
                    result.update(text=prior["text"], review="incomplete")
                    if s.manifest["kind"] in {"research", "pilot"}:
                        result.update(
                            status="unreviewed",
                            intent=prior.get("intent"),
                            closed=False,
                            sha256=digest(prior["text"]),
                        )
        s.log.checkpoint(label, result)
        print(name, result["status"], result.get("interruption", ""), flush=True)

    jobs = s.manifest["jobs"]
    if s.manifest["kind"] == "pilot" and s.cap["parallel"] > 2:
        # Independent arms have disjoint packets and share the same dispatch semaphore.
        await pair(*(run_job(job) for job in jobs))
    else:
        for job in jobs:
            await run_job(job)
    s.log.verify()
