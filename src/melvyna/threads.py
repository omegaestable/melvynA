"""Persistent assignment queue and cross-journal mathematical consultation locks."""

import re
from contextlib import closing

from .collaboration import field
from .credentials import ProblemError
from .providers import ROSTER
from .storage import Journal, digest
from .tasks import assign, register

__all__ = [
    "account",
    "advances",
    "assign",
    "candidate",
    "dossier",
    "lock_branch",
    "register",
    "snapshot",
]


def dossier(state, graph, tid, author):
    if not tid:
        return {}
    task = state["tasks"][tid]
    entry = next(e for e in graph.interventions() if e["receipt"] == task["thread"])
    # Keep the full original derivation. Only transfer mathematical notes, never reviews.
    evidence = {
        r["slot"]: r["text"]
        for r in entry["responses"]
        if r["role"] in ("sol", "postdoc") and r["status"] == "ok" and entry["author"] == author
    }
    return {
        "active_assignment": task["task"],
        "thread": task["thread"],
        "previous_professor": entry["brief"],
        "subsequent_checks": evidence,
    }


def qualification(log):
    """A provisional diagnosis before a failed Sol stage cannot qualify a consultation."""
    diagnosis = log.result("diagnosis/sol" if log.manifest.get("sol") else "diagnosis") or {}
    errors = [log.result("sol_error/" + phase) for phase in ("develop", "strengthen")]
    return bool(diagnosis.get("confirmed")) and not any(errors), diagnosis, errors


def account(state, item, log):
    from .packets import record
    from .scoped import account as account_scope

    record(state, log)
    account_scope(state, item, log)
    if item["stage"] == "council" and log.manifest.get("math_protocol") == 2:
        from .erdos_agenda import summary

        item["math"] = summary(log)
        claim = item["math"]["author_claim"]
        if claim in ("repeat", "missing", "unclassified"):
            reason = {
                "repeat": "Repeated result or no surviving proposition",
                "missing": "Missing manuscript or unrecognized intent",
                "unclassified": "Incomplete partial headings or missing or ambiguous DELTA",
            }[claim]
            item.setdefault("skip", reason)
    if item.get("disposition") and log.manifest.get("obligation"):
        state["obligations"][log.manifest["obligation"]]["disposition"] = item["disposition"]
    if item["stage"] != "exchange":
        return
    m = log.manifest
    for task in state["tasks"].values():
        thread = state["threads"][task["thread"]]
        if thread["run"] == log.id:
            coverage = (log.result("integration/1") or {}).get("coverage", {})
            if result := coverage.get(task["task"]["id"]):
                task.update(assessment=result, assessment_run=log.id)
    if m.get("expert_protocol"):
        item["question"] = m["blocker"]["question"]
    if m.get("professor_waves"):
        item["planned"] = True
        item["question"] = m["blocker"]["question"]
        item["qualified"], diagnosis, errors = qualification(log)
        if not log.call("consult"):
            context = log.result("context/consult") or {}
            if context.get("fits") is False:
                item["consultation_overflow"] = context
            initial = log.result("diagnosis") or {}
            item["skip"] = (
                (log.result("handoff_error") or {}).get("error")
                or next((e["error"] for e in errors if e), None)
                or item.get("skip")
                or (log.result("exchange/stopped") or {}).get("reason")
                or (diagnosis.get("state") if not diagnosis.get("confirmed") else None)
                or (initial.get("state") if not initial.get("confirmed") else None)
                or (log.result("result/research") or {}).get("interruption")
                or "Incomplete development or task coverage"
            )


def candidate(log, author):
    """Use the actual end-of-panel obstruction and surviving student derivations."""
    from .council import assignments

    notes = {}
    gap = ""
    for name, seats in assignments(log.manifest).items():
        if seats["author"] != author:
            continue
        for role in ("postdoc", "postdoc_builder", "postdoc_tester", "author"):
            slot = name + "/" + role
            if role == "author" and log.manifest.get("solution"):
                version = (log.result("result/" + name) or {}).get("version", 1)
                if version > 1:
                    slot = f"{name}/{version - 1}/repair"
            row = log.call(slot)
            if not row or row["status"] != "ok":
                continue
            reply = log.get(row["receipt"])
            if reply["actual"] != (ROSTER["kimi"] if role == "postdoc" else author):
                continue
            text = reply["text"].strip()
            if role == "postdoc":
                candidate_gap = field(text, "GAP")
                if (not candidate_gap or log.manifest.get("informed")) and log.manifest.get(
                    "obligation"
                ):
                    card = log.result("card/" + row["slot"]) or {}
                    gaps = [f["value"] for f in card.get("fields", []) if f["label"] == "GAP"]
                    if len(gaps) == 1 and len(gaps[0]) <= 2000:
                        candidate_gap = gaps[0]
                if candidate_gap or not log.manifest.get("informed"):
                    gap = candidate_gap
            elif text:
                from .erdos_agenda import reports_repeat

                if log.manifest.get("expert_protocol"):
                    if reports_repeat(text) or row["model"] != author:
                        continue
                elif field(text, "REPEATS"):
                    continue
                notes[row["slot"]] = {"text": text, "receipt": row["receipt"]}
    if log.manifest.get("math_protocol") == 2:
        from .erdos_agenda import obstruction

        gap = obstruction(log, notes).get("question", "")
    return gap, notes


def advances(notes, previous):
    from .theory import duplicate

    def claims(values):
        return [field(v, "CLAIM") or v for v in values]

    old = claims(previous)
    return any(not any(duplicate(value, prior) for prior in old) for value in claims(notes))


def lock_branch(log, claims, key):
    """Serialize comparison across campaigns, including the original single-problem lock."""
    import sqlite3

    from .theory import duplicate

    m = log.manifest
    question = m["blocker"]["question"]
    parent = m["council_parent"]
    with closing(Journal(parent["run"], log.path.parents[1])) as source:
        source.verify()
        gap, evidence = candidate(source, m["jobs"][0]["seats"]["author"])
        if (
            not evidence
            or gap != question
            or len(gap) < 20
            or any(digest(j["problem"]) != key for j in source.manifest["jobs"])
        ):
            raise ProblemError("Missing new mathematical gap or development")
    with closing(sqlite3.connect(claims / "branches.db", timeout=10)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS branches(problem,owner PRIMARY KEY,question)")
        db.execute("BEGIN IMMEDIATE")
        owners = dict(db.execute("SELECT owner,question FROM branches WHERE problem=?", (key,)))
        root = claims / key
        if root.exists():
            old = root.read_text(encoding="ascii")
            if not re.fullmatch("[a-f0-9]{16}", old):
                raise ProblemError("Unresolved consultation owner")
            with closing(Journal(old, log.path.parents[1])) as prior:
                owners[old] = prior.manifest["blocker"]["question"]
        for owner, previous in owners.items():
            if owner != log.id and duplicate(question, previous):
                raise ProblemError("A consultation is already reserved for this mathematical gap")
            if owner != log.id:
                with closing(Journal(owner, log.path.parents[1])) as earlier:
                    prior_memory = earlier.manifest["jobs"][0].get("research_memory", {})
                    old = prior_memory.get("student_developments", {})
                    if old and not advances([v["text"] for v in evidence.values()], old.values()):
                        raise ProblemError(
                            "No new mathematical development since prior consultation"
                        )
        if not root.exists():
            try:
                with root.open("x", encoding="ascii") as handle:
                    handle.write(log.id)
            except FileExistsError:
                raise ProblemError("Concurrent consultation reservation") from None
        db.execute("INSERT OR IGNORE INTO branches VALUES(?,?,?)", (key, log.id, question))


def snapshot(state, log):
    """Project dispatch and completion checkpoints without modifying provider evidence."""
    rows = log.rows()
    rates = log.manifest.get("price_ceiling", {})
    data = {
        "charges": {},
        "models": {},
        "errors": [],
        "success": 0,
        "completed": 0,
        "reserved": sum(r["reserve"] for r in rows),
        "professor_calls": 0,
        "handoff": log.result("handoff_error"),
        "context_bytes": {},
        "uncertain": [],
        "paid_slots": [],
        "call_issues": [],
        "returned_calls": 0,
    }
    if (context := log.result("context/consult")) and not context["fits"]:
        data["consultation_overflow"] = context
    if log.manifest.get("professor_waves") and not log.manifest.get("opening_protocol"):
        data.update(
            question=log.manifest["blocker"]["question"],
            qualified=qualification(log)[0],
        )
    for label, artifact in log.db.execute(
        "SELECT label,artifact FROM checkpoints WHERE label LIKE 'context/%' OR label LIKE 'sol_error/%'"
    ):
        check = log.get(artifact)
        if label.startswith("sol_error/"):
            data["errors"].append([label, "Sol step incomplete", check])
        elif not check["fits"]:
            data["errors"].append([label, "preflight overflow", check])
    for row in rows:
        role = row["role"]
        model = row["model"]
        stats = data["models"].setdefault(
            model,
            {
                "calls": 0,
                "input": 0,
                "output": 0,
                "missing_usage": 0,
                "estimated_usd": 0,
                "unknown_reserve": 0,
            },
        )
        stats["calls"] += 1
        receipt = log.get(row["receipt"]) if row["receipt"] else {}
        if row["status"] != "ok":
            data["errors"].append([row["slot"], row["status"], receipt.get("error")])
        if (
            row["status"] == "ok"
            and receipt.get("text", "").strip()
            and receipt.get("actual") == model
        ):
            data["returned_calls"] += 1
        else:
            status = row["status"]
            if status == "ok":
                status = "blank" if not receipt.get("text", "").strip() else "wrong_model"
            data["call_issues"].append(
                {"slot": row["slot"], "status": status, "error": receipt.get("error")}
            )
        usage = receipt.get("usage") or {}
        a = usage.get("input_tokens", usage.get("prompt_tokens"))
        b = usage.get("output_tokens", usage.get("completion_tokens"))
        stats["input"] += a or 0
        stats["output"] += b or 0
        if a is None or b is None:
            stats["missing_usage"] += 1
        if role not in ("sol", "professor", "opening"):
            continue
        data["paid_slots"].append(row["slot"])
        data["charges"][role] = data["charges"].get(role, 0) + row["reserve"]
        if role == "opening":
            data["opening_status"] = row["status"]
        size = (log.path / "objects" / row["request"]).stat().st_size
        preflight = log.result("context/" + row["slot"]) or {}
        data["context_bytes"][row["slot"]] = [
            size,
            preflight.get("limit_bytes", log.limits["input"]),
        ]
        if row["status"] in ("unknown", "pending"):
            data["uncertain"].append(row["slot"])
        if a is None or b is None or row["status"] in ("unknown", "pending"):
            stats["unknown_reserve"] += row["reserve"]
        else:
            x, y = (
                log.manifest["sol"]["rates"] if role == "sol" else (rates["input"], rates["output"])
            )
            stats["estimated_usd"] += (x * a + y * b) / 1e6
        if role == "professor":
            data["professor_calls"] += 1
            data["completed"] += int(bool(row["receipt"]))
            wave = row["slot"].split("-")[-1] if "-" in row["slot"] else "1"
            if log.result("consultation/wave-" + wave + "/tasks"):
                data["success"] += 1
                data["last_success"] = row["finished"]
            elif err := log.result("consultation/wave-" + wave + "/error"):
                data["errors"].append([row["slot"], err])
    for job in log.manifest.get("jobs", []):
        body = log.result("result/" + job["id"]) or {}
        if body.get("intent") in ("proof", "disproof") and body.get("text"):
            data["latest_complete"] = {
                "run": log.id,
                "digest": digest(body["text"]),
                "reviewers": [
                    r["family"]
                    for r in body["review"]
                    if r["candidate"] == digest(body["text"])
                    and r["statement"] == digest(job["problem"])
                ],
            }
    return data
