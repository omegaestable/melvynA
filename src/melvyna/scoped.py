"""Bind scope decisions to the actual frozen drafts and blind dispatches."""

import json
import re

from .collaboration import task_coverage
from .domain import gate, parse_review
from .storage import digest, encode
from .tasks import load, migrate, transition

INSTRUCTION = """
For the assigned obligation and each inherited contract you explicitly use, give
exactly one line TASK <id>: OPEN, RESOLVED or
REFUTED followed by a specific reason on that line. Use the opaque ID. Put this
inside DERIVATION in partial work, or in a TeX comment in a complete article.
Report OPEN if even one part of the acceptance test remains unsupported.
"""
REFEREE = """
Also check every part of the separate scope_test against this manuscript.
Prepend exactly one line ACCEPTANCE: RESOLVED, ACCEPTANCE: REFUTED or ACCEPTANCE: OPEN.
Use OPEN for a narrower lemma, a missing premise or an unanswered subtest.
Then give the normal four sections on the correctness of the standalone lemma.
"""


def split_decision(text):
    match = re.fullmatch(r"ACCEPTANCE: (OPEN|RESOLVED|REFUTED)\r?\n(.+)", text.strip(), re.DOTALL)
    return (match[1], match[2]) if match else ("OPEN", text)


def blind_packet(log, row):
    request = log.get(row["request"])
    messages = request.get("messages", [])
    if [m.get("role") for m in messages] != ["system", "user"]:
        return None
    try:
        packet = json.loads(messages[-1]["content"])
    except (ValueError, TypeError):
        return None
    if not isinstance(packet, dict) or messages[-1]["content"] != encode(packet):
        return None
    return packet


def verified_full(log, job, result):
    """Double-check root votes against the original two receipts, including the seats."""
    from .council import assignments
    from .solution import eligible
    from .workflows import family

    if not eligible(result, job["problem"]):
        return False
    seats = job.get("seats") or assignments(log.manifest)[job["id"]]
    packet = {"original": job["problem"], "manuscript": result["text"]}
    if job.get("sources"):
        packet["sources"] = job["sources"]
    reports = []
    for role in ("referee_a", "referee_b"):
        slot = f"{job['id']}/{result['version']}/{role}"
        row = log.call(slot)
        if (
            not row
            or row["status"] != "ok"
            or row["role"] != role
            or row["model"] != seats[role]
            or blind_packet(log, row) != packet
        ):
            return False
        reply = log.get(row["receipt"])
        if reply.get("actual") != seats[role]:
            return False
        reports.append(
            parse_review(
                reply["text"],
                job["problem"],
                result["text"],
                role,
                family(row["model"]),
                review_format=log.manifest.get("review_format", 1),
            )
        )
    excluded = {family(seats["author"]), family(log.manifest["postdoc"])}
    return gate(job["problem"], result["text"], reports, excluded) and (
        [r.model_dump() for r in reports] == result["review"]
    )


def check_lemma(log, job, body, lemma, contract):
    from .council import assignments
    from .solution import partial_fields
    from .swarm import review
    from .workflows import family, manuscript

    name = job["id"]
    seats = assignments(log.manifest)[name]
    text = lemma.get("text", "")
    fields = partial_fields(
        body.get("text", ""), flexible=bool(log.manifest.get("expert_protocol"))
    )
    version = body.get("version", 1)
    author_slot = f"{name}/{version - 1}/repair" if version > 1 else name + "/author"
    source = log.call(author_slot)
    if not source or source["status"] != "ok":
        return None
    receipt = log.get(source["receipt"])
    if not (
        body.get("intent") == "partial"
        and fields
        and receipt["actual"] == source["model"] == seats["author"]
        and manuscript(receipt["text"]) == ("partial", body["text"])
        and lemma.get("parent") == body.get("sha256") == digest(body["text"])
        and lemma.get("sha256") == digest(text)
        and text == fields["BEST"] + "\n\n" + fields["DERIVATION"]
    ):
        return None
    packet = {"original": job["problem"], "manuscript": text, "scope_test": contract}
    reports = []
    decisions = []
    slots = [author_slot]
    review_id = "lemma-revision" if version > 3 else "lemma"
    for role in ("referee_a", "referee_b"):
        slot = f"{name}/{review_id}/{role}"
        row = log.call(slot)
        if not row or row["status"] != "ok" or row["role"] != role:
            continue
        reply = log.get(row["receipt"])
        if (
            reply.get("actual") != seats[role]
            or row["model"] != seats[role]
            or blind_packet(log, row) != packet
            or log.get(row["request"])["messages"][0]["content"]
            != review(role, "lemma") + REFEREE + log.manifest.get("review_guidance", "")
        ):
            continue
        decision, report = split_decision(reply["text"])
        reports.append(
            parse_review(
                report,
                job["problem"],
                text,
                role,
                family(seats[role]),
                review_format=log.manifest.get("review_format", 1),
            )
        )
        decisions.append(decision)
        slots.append(slot)
    passed = gate(
        job["problem"], text, reports, {family(seats["author"]), family(seats["postdoc"])}
    )
    return {
        "review_state": "passed"
        if passed
        else "failed"
        if any(r.verdict != "pass" for r in reports) or len(reports) == 2
        else "pending",
        "artifact": digest(text),
        "reviewer_families": [r.family for r in reports],
        "slots": slots,
        "decisions": decisions,
    }


def partial_task_text(text):
    """Normalize a field boundary, retaining all duplicate or conflicting declarations."""
    return re.sub(r"(?m)^DERIVATION:[ \t]+(?=TASK )", "", text)


def account(state, item, log):
    """An assessment can request review. Only the exact reviewed scope can retire work."""
    migrate(state)
    m = log.manifest
    tasks = state["tasks"]
    stage = item["stage"]
    tid = item.get("assignment")
    name = m["jobs"][0]["id"]
    result = log.result("result/" + name) or {}
    contracts = m.get("task_contracts", {})
    coverage = log.result("inherited_task_coverage") or {}
    if stage == "council":
        text = result.get("text", "")
        # Referencing an inherited ID requires an assessment, never a second priority.
        inherited = {k: v for k, v in m.get("inherited_contracts", {}).items() if k in text}
        contracts = {**contracts, **inherited}
        declared = set(contracts)
        if m.get("evidence_protocol") == 1 and m.get("obligation"):
            declared.add(m["obligation"])
        if m.get("expert_protocol") and result.get("intent") == "partial":
            # An inline "DERIVATION: TASK ..." is still an explicit declaration.
            text = partial_task_text(text)
        coverage = task_coverage(
            [{"id": key} for key in declared],
            re.sub(r"(?m)^%[ \t]*TASK ", "TASK ", text),
        )
        if (key := m.get("obligation")) in declared and key not in contracts:
            if key in coverage:
                item["disposition"] = coverage[key]
            else:
                item["coverage_errors"] = [key]
    required = set(contracts)
    if tid:
        required.add(tid)
    if stage == "exchange":
        inherited = m.get("council_parent", {}).get("task_list", {}).get("tasks", [])
        ids = {t["id"] for t in inherited}
        required.update(
            k for k, r in tasks.items() if r["task"]["id"] in ids and r["task"] in inherited
        )
    for key in sorted(required):
        if key not in tasks:
            item.setdefault("coverage_errors", []).append(key)
            continue
        t = load(tasks[key])
        if (
            t.run == log.id
            or getattr(t, "assessment_run", None) == log.id
            or t.mathematical_disposition != "open"
        ):
            continue
        status = coverage.get(key if stage == "council" else t.task["id"])
        if stage == "council" and not contracts and result.get("text"):
            status = {"status": "OPEN", "reason": "Historical draft without scope attestation"}
        mismatch = contracts and contracts.get(key) != t.contract(key)
        unknown = [r["slot"] for r in log.rows() if r["status"] in ("unknown", "pending")]
        if not status or mismatch:
            item.setdefault("coverage_errors", []).append(key)
            tasks[key] = transition(
                t,
                "blocked",
                "Missing or mismatched task coverage",
                next_test="Reconcile incomplete dispatches and obtain explicit coverage"
                if unknown
                else "Obtain a disposition and reason for the frozen scope",
                run=log.id,
                slots=unknown,
            ).model_dump()
            continue
        if stage == "exchange" or key != tid:
            tasks[key] = transition(
                t,
                "assessment",
                status["reason"],
                assessment=status,
                assessment_run=log.id,
                assessment_slots=["research/postdoc"]
                if stage == "exchange"
                else [name + "/author"],
                review_state="pending"
                if status["status"] != "OPEN" and t.review_state != "passed"
                else t.review_state,
            ).model_dump()
            continue
        intent = result.get("intent")
        evidence = (
            "candidate"
            if intent == "proof"
            else "counterexample"
            if intent == "disproof"
            else "partial"
        )
        version = result.get("version", 1)
        slot = f"{name}/{version - 1}/repair" if version > 1 else name + "/author"
        source = log.call(slot)
        if not (source and source["status"] == "ok" and result.get("text")):
            tasks[key] = transition(
                t,
                "blocked",
                "Missing usable author evidence",
                run=log.id,
                slots=unknown,
                next_test="Reconcile the author receipt before reassignment",
            ).model_dump()
            continue
        lemma = log.result("lemma/" + name)
        check = (
            check_lemma(log, m["jobs"][0], result, lemma, contracts[key])
            if lemma and contracts
            else None
        )
        decision = status["status"]
        if m.get("expert_protocol") == 2:
            item["disposition"] = status
        info = check or {
            "slots": [slot],
            "artifact": digest(result["text"]),
            "review_state": "not_requested" if decision == "OPEN" else "pending",
            "reviewer_families": [],
        }
        votes = info.pop("decisions", [])
        proposed_test = None
        if m.get("closure_first") and intent == "partial":
            from .solution import partial_fields

            proposed_test = (partial_fields(result["text"]) or {}).get("TEST")
        if check:
            evidence = "counterexample" if decision == "REFUTED" else "candidate"
        t = transition(
            t,
            "attempt",
            status["reason"],
            run=log.id,
            evidence_state=evidence,
            next_test=(lemma or {}).get("test") or proposed_test or t.acceptance,
            acceptance_votes=votes,
            **info,
        )
        if (
            t.review_state == "passed"
            and decision in ("RESOLVED", "REFUTED")
            and votes == [decision] * 2
        ):
            t = transition(
                t,
                decision.lower() + "_for_scope",
                status["reason"],
                next_test="Check the remaining implication to the parent separately",
            )
        elif unknown and t.review_state == "pending":
            t = transition(
                t,
                "blocked",
                "Missing blind-review receipt",
                next_test="Reconcile " + ", ".join(unknown),
            )
        elif t.review_state == "passed":
            t = transition(
                t,
                "assessment",
                "Reviewed lemma does not establish the entire acceptance test",
                next_test=t.acceptance,
            )
        tasks[key] = t.model_dump()
        if t.work_state in ("blocked", "complete"):
            item["skip"] = "Scoped work closed or awaiting reconciliation. No automatic escalation."
    if item.get("coverage_errors"):
        item["skip"] = "Missing explicit task coverage. Repair the handoff before escalation."
