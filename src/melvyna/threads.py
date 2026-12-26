"""Persistent assignment queue and cross-journal mathematical consultation locks."""

import re
from contextlib import closing

from .collaboration import field
from .credentials import ProblemError
from .providers import ROSTER
from .storage import Journal, digest


def register(state, graph):
    threads = state.setdefault("threads", {})
    tasks = state.setdefault("tasks", {})
    for entry in graph.interventions():
        key = entry["receipt"]
        if key in threads:
            continue
        run = next((r for r in state["runs"] if r["id"] == entry["run"]), {})
        threads[key] = {
            "run": entry["run"],
            "slot": entry["slot"],
            "claim": entry["claim"],
            "parent": run.get("assignment"),
            "author": entry["author"],
        }
        for task in entry["brief"].get("tasks", []):
            tid = digest([key, task["id"]])[:20]
            tasks[tid] = {
                "thread": key,
                "task": task,
                "owner": "Kimi",
                "status": "open",
                "attempts": [],
            }


def assign(state, graph, m):
    if any(j.get("isolated") for j in m["jobs"]):
        return
    from .theory import INACTIVE

    queue = []
    for i, t in state["tasks"].items():
        if state.get("obligations", {}).get(i, {}).get("stale", 0) >= 2:
            continue
        claim = state["threads"][t["thread"]]["claim"]
        if graph.get(claim)["status"] in INACTIVE:
            t["status"] = "stale"
        if t["status"] in ("open", "review required"):
            queue.append((len(t["attempts"]) + len(state.get("prior_visits", {}).get(i, [])), i))
    if not queue:
        return
    _, tid = min(queue)
    t = state["tasks"][tid]
    m["assignment"] = tid
    for job in m["jobs"]:
        t.setdefault("teams", {})[job["team"]] = job["group"]
        job["focus"] += (
            "\nPriority Professor assignment "
            + tid
            + ". "
            + t["task"]["question"]
            + " Supply the requested evidence. "
            "Keep the distinction between a restricted result and the target."
        )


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


def account(state, item, log):
    from .packets import record

    record(state, log)
    tid = item.get("assignment")
    if tid and item["stage"] == "council":
        task = state["tasks"][tid]
        if log.id in task["attempts"]:
            return
        task["attempts"].append(log.id)
        for job in log.manifest["jobs"]:
            result = log.result("result/" + job["id"]) or {}
            lemma = log.result("lemma/" + job["id"]) or {}
            if (
                log.manifest.get("informed")
                and lemma.get("standalone_pass")
                and lemma.get("independent_pair")
                and lemma.get("parent") == result.get("sha256")
                and lemma.get("sha256") == digest(lemma["text"])
                and tid in lemma["text"]
            ):
                task.setdefault("local_reviews", []).append(
                    {
                        "run": log.id,
                        "job": job["id"],
                        "version": lemma["sha256"],
                        "gap": lemma["gap"],
                        "scope": "lemma",
                    }
                )
            if (
                result.get("standalone_pass")
                and result.get("independent_pair")
                and tid in result["text"]
            ):
                task.setdefault("reviewed_candidates", []).append(
                    {"run": log.id, "job": job["id"], "version": digest(result["text"])}
                )
    if item["stage"] != "exchange":
        return
    m = log.manifest
    if tid:
        task = state["tasks"][tid]
        result = (log.result("inherited_task_coverage") or {}).get(task["task"]["id"])
        if result:
            task.update(assessment=result, assessment_run=log.id)
            if result["status"] == "OPEN":
                task["status"] = "open"
            else:
                task["status"] = "review required"
                # This closes a work assignment only. It never promotes a claim.
                reviewed = task.get("reviewed_candidates", [])
                if any(
                    c["run"] == m["council_parent"]["run"]
                    and c["job"] + "/author"
                    in m["jobs"][0]["research_memory"]["student_developments"]
                    for c in reviewed
                ):
                    task["status"] = (
                        "resolved" if result["status"] == "RESOLVED" else "refutation reported"
                    )
    for task in state["tasks"].values():
        thread = state["threads"][task["thread"]]
        if thread["run"] != log.id:
            continue
        coverage = (log.result("integration/1") or {}).get("coverage", {})
        result = coverage.get(task["task"]["id"])
        if result:
            task.update(assessment=result, assessment_run=log.id)
            # Still assign each new task to a specialist council.
    if m.get("professor_waves"):
        item["planned"] = True
        item["question"] = m["blocker"]["question"]
        diagnosis = log.result("diagnosis/sol" if m.get("sol") else "diagnosis") or {}
        item["qualified"] = bool(diagnosis.get("confirmed"))
        if not log.call("consult"):
            item["skip"] = (
                (log.result("result/research") or {}).get("interruption")
                or (log.result("handoff_error") or {}).get("error")
                or diagnosis.get("state")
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
            elif text and not field(text, "REPEATS"):
                notes[row["slot"]] = {"text": text, "receipt": row["receipt"]}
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
    }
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
        usage = receipt.get("usage") or {}
        a = usage.get("input_tokens", usage.get("prompt_tokens"))
        b = usage.get("output_tokens", usage.get("completion_tokens"))
        stats["input"] += a or 0
        stats["output"] += b or 0
        if a is None or b is None:
            stats["missing_usage"] += 1
        if role not in ("sol", "professor", "opening"):
            continue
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
    return data
