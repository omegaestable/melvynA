"""Isolated role packets, bounded repair and blind review."""

import asyncio
import json
import re
import time

from .credentials import ProblemError
from .domain import Blocker, Claim, Ledger, gate, parse_review
from .evaluation import prompt_digest
from .roles import DIAGNOSIS, POLICY, QUICK, SEARCH_PLAN, SYNTHESIS, card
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


def lead(r, limit):
    if not r.text.strip():
        return ""
    if r.status == "ok":
        return excerpt(r.text, limit)
    if r.status == "incomplete" and r.error == "truncated":
        return "[unfinished, verify before use] " + excerpt(r.text, limit)
    return ""


def manuscript(text):
    line, _, body = text.strip().partition("\n")
    match = re.fullmatch(r"STATUS:\s*(PROOF|DISPROOF|PARTIAL)", line.strip())
    return (match[1].lower(), body.strip()) if match else ("unclassified", text.strip())


def professor_task_list(text):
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
    return {"summary": summary.strip(), "tasks": cleaned}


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
        system = card(role) + ("\n" + QUICK if s.manifest.get("quick") else "")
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


async def solve(s, job):
    name = job["id"]
    m = s.manifest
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
        disposition = "submitted"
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
        if m["kind"] == "research":
            if "literature" in seats:
                contributors.add(family(seats["literature"]))
                study = await research_literature(s, job)
                if study.get("text") and study["status"] != "rejected":
                    packet["literature_notes"] = {
                        "transcription_check": study["status"],
                        "unverified_proposal": excerpt(study["text"], 3200),
                    }
            attempts = await pair(
                *(
                    s.ask(
                        name + "/" + role,
                        role,
                        seats[role],
                        card(role)
                        + (
                            "\n" + SEARCH_PLAN
                            if role == "strategy"
                            and not job.get("sources")
                            and not job.get("arxiv_query")
                            else ""
                        ),
                        packet,
                    )
                    for role in ("strategy", "skeptic")
                )
            )
            routes = [
                r.text
                if r.status == "ok"
                else "[Unfinished, verify] " + r.text
                if r.error == "truncated" and r.text.strip()
                else ""
                for r in attempts
            ]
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
        base_attempts = list(routes)
        if m.get("blocker"):
            b = Blocker.model_validate(m["blocker"])
            report = await s.ask(
                name + "/postdoc",
                "postdoc",
                m["postdoc"],
                POLICY + "\n" + DIAGNOSIS,
                handoff(
                    s,
                    POLICY + "\n" + DIAGNOSIS,
                    {**packet, "obstruction": b.model_dump()},
                    "attempts",
                    routes,
                ),
            )
            opinion = report.text if report.status == "ok" else ""
            decision, _, reason = opinion.strip().partition("\n")
            confirmed = ready and decision.strip() == "BLOCKED" and len(reason.strip()) >= 40
            s.log.checkpoint(
                "diagnosis",
                {
                    "confirmed": confirmed,
                    "packet": digest(b.model_dump()),
                    "opinion": opinion,
                    "postdoc": m["postdoc"],
                },
            )
            contributors.add(family(m["postdoc"]))
            if opinion:
                routes.append(excerpt(reason.strip() or opinion, 5200))
            elif report.error == "truncated" and report.text:
                routes.append("[Unfinished postdoc note, verify] " + excerpt(report.text, 5200))
            else:
                s.log.checkpoint("postdoc_error", {"error": report.error or report.status})
        if m.get("allow_openai") and m.get("blocker") and confirmed:
            rounds = []
            professor_caps = m.get(
                "professor_output_caps",
                [m["limits"].get("professor_output", m["limits"]["output"])],
            )
            for wave in range(1, m.get("professor_waves", 1) + 1):
                output_cap = professor_caps[wave - 1]
                prior = [
                    {
                        "wave": item["wave"],
                        "summary": item["tasks"]["summary"][:500],
                        "tasks": [
                            {
                                "id": task["id"][:60],
                                "question": task["question"][:200],
                                "why_decisive": task["why_decisive"][:150],
                                "expected_evidence": task["expected_evidence"][:150],
                            }
                            for task in item["tasks"]["tasks"]
                        ],
                        "cheap_findings": [
                            {"role": finding["role"], "finding": finding["text"][:600]}
                            for finding in item["cheap_findings"]
                        ],
                        "postdoc": item.get("postdoc", "")[:700],
                    }
                    for item in rounds
                ]
                answer = await s.consult(b, wave=wave, output_cap=output_cap, prior=prior or None)
                if answer.status != "ok":
                    s.log.checkpoint(
                        f"consultation/wave-{wave}/error",
                        {"status": answer.status, "error": answer.error, "output_cap": output_cap},
                    )
                    if answer.error not in ("truncated", "no_visible_answer"):
                        break
                    rounds.append(
                        {
                            "wave": wave,
                            "tasks": {"summary": "No visible Professor task list.", "tasks": []},
                            "cheap_findings": [],
                            "postdoc": "",
                        }
                    )
                    continue
                try:
                    tasks = professor_task_list(answer.text)
                except ProblemError as exc:
                    s.log.checkpoint(
                        f"consultation/wave-{wave}/error",
                        {
                            "status": "invalid_task_list",
                            "error": str(exc),
                            "output_cap": output_cap,
                        },
                    )
                    break
                s.log.checkpoint(
                    f"consultation/wave-{wave}/tasks",
                    {"output_cap": output_cap, **tasks},
                )
                wave_packet = {
                    "original": problem,
                    "obstruction": b.model_dump(),
                    "task_list": tasks,
                }

                async def cheap(role, wave=wave, wave_packet=wave_packet):
                    return await s.ask(
                        f"{name}/professor-wave-{wave}/{role}",
                        role,
                        seats["author"],
                        card(role)
                        + "\nExecute every applicable assignment in the Professor's task list. "
                        "Do not treat the Professor's authority as evidence. Show derivations, "
                        "check counterexamples and edge cases, and mark each task done or unresolved. "
                        "Keep this report under 700 words.",
                        wave_packet,
                    )

                cheap_receipts = await pair(cheap("reconstruct"), cheap("skeptic"))
                findings = [
                    {
                        "role": role,
                        "status": receipt.status,
                        "error": receipt.error,
                        "text": receipt.text[:1800],
                    }
                    for role, receipt in zip(("reconstruct", "skeptic"), cheap_receipts)
                ]
                s.log.checkpoint(f"professor-wave-{wave}/cheap-findings", {"findings": findings})
                postdoc_packet = {
                    "original": problem,
                    "attempts": [attempt[:2500] for attempt in base_attempts],
                    "obstruction": b.model_dump(),
                    "professor_tasks": {
                        "summary": tasks["summary"][:800],
                        "tasks": [
                            {
                                "id": task["id"][:80],
                                "question": task["question"][:400],
                                "why_decisive": task["why_decisive"][:400],
                                "expected_evidence": task["expected_evidence"][:400],
                            }
                            for task in tasks["tasks"]
                        ],
                    },
                    "cheap_findings": findings,
                }
                followup = await s.ask(
                    f"{name}/postdoc/wave-{wave}",
                    "postdoc",
                    m["postdoc"],
                    POLICY + "\n" + DIAGNOSIS,
                    postdoc_packet,
                )
                opinion = followup.text if followup.status == "ok" else ""
                decision, _, reason = opinion.strip().partition("\n")
                remains_blocked = (
                    ready and decision.strip() == "BLOCKED" and len(reason.strip()) >= 40
                )
                s.log.checkpoint(
                    f"diagnosis/wave-{wave}",
                    {
                        "confirmed": remains_blocked,
                        "packet": digest(b.model_dump()),
                        "opinion": opinion,
                        "postdoc": m["postdoc"],
                        "wave": wave,
                    },
                )
                rounds.append(
                    {
                        "wave": wave,
                        "tasks": tasks,
                        "cheap_findings": findings,
                        "postdoc": reason.strip() if remains_blocked else opinion[:1200],
                    }
                )
                routes.extend(
                    [
                        f"Professor wave {wave} task list: {tasks['summary'][:1000]}",
                        *[
                            f"{finding['role']} ({finding['status']}/{finding['error']}): {finding['text'][:1200]}"
                            for finding in findings
                        ],
                        f"Kimi postdoc after wave {wave}: "
                        + (reason.strip()[:1500] if remains_blocked else opinion[:1500]),
                    ]
                )
                if not remains_blocked:
                    break
        system = card("author")
        if m["kind"] == "research":
            system += "\n" + SYNTHESIS
            draft_packet = handoff(s, system, packet, "proposed_routes", routes)
        else:
            draft_packet = {**packet, "proposed_routes": routes}
        draft = await s.ask(
            name + "/author",
            "author",
            seats["author"],
            system,
            draft_packet,
        )
        if draft.status == "ok":
            disposition, candidate = manuscript(draft.text)
        elif m["kind"] == "research" and (any(routes) or lead(draft, 3200)):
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
        if m["kind"] == "audit":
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
    if s.manifest["roles"] != prompt_digest(s.manifest["kind"], s.manifest.get("quick", False)):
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
