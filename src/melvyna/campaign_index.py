"""Read-only journal projection. All generated material stays under private audits."""

import json
import re
from collections import Counter
from contextlib import closing

from . import council, threads
from .credentials import ProblemError
from .domain import parse_review
from .frontier import FLOOR, GAP
from .scoped import blind_packet, split_decision
from .storage import HOME, Journal, digest, encode, save, write
from .tasks import AXES, load
from .workflows import family


def handoffs(state):
    """Index unverified claims alongside their open tests, separately from the theorem."""
    opening = state.get("opening_evidence", {})
    for run in state["runs"]:
        if run["id"] == opening.get("run") and (packet := opening.get("proof_packet")):
            yield {
                "run": run["id"],
                "route": "opening-crux",
                "source": "opening-proof.json",
                "sha256": packet["candidate"]["sha256"],
                "gap": packet["open_implication"],
                "test": packet["test"],
            }
        if run.get("math_checkpoint"):
            yield run["math_checkpoint"]
        if advice := run.get("advisory"):
            yield {
                "run": run["id"],
                "route": advice["priority"],
                "source": "advisory",
                "sha256": digest(advice),
                "best": advice.get("strongest"),
                "gap": advice.get("gap"),
                "test": advice["test"],
            }


def expert_progress(state):
    """Separate genuine dispatches from nominations, local failures and model claims."""
    runs = state["runs"]
    pending, nominations, supervision = [], [], []
    for row in runs:
        if (
            row.get("stage") == "exchange"
            and row.get("qualified")
            and not row.get("professor_calls")
        ):
            context = row.get("consultation_overflow") or next(
                (e[2] for e in row.get("errors", []) if e[0] == "context/consult" and len(e) > 2),
                {},
            )
            pending.append(
                {
                    "run": row["id"],
                    "question": row.get("question"),
                    "reason": (
                        f"Needs decomposition, {context['request_bytes']} bytes for "
                        f"{context['limit_bytes']} allowed"
                        if context
                        else row.get("skip") or "Awaiting dispatch"
                    ),
                    "automatic_retry": False,
                }
            )
        if (
            row.get("stage") == "council"
            and row.get("done")
            and state.get("config", {}).get("expert_protocol")
        ):
            nominations.append(
                {
                    "run": row["id"],
                    "during": row.get("during"),
                    "obligation": row.get("obligation"),
                    "exchange": row.get("exchange"),
                    "reason": row.get("skip")
                    or row.get("nomination_wait")
                    or (
                        "Exchange created"
                        if row.get("exchange")
                        else "Awaiting foreground decision"
                        if state["config"].get("gap")
                        else "No blocker configured"
                    ),
                }
            )
        if row.get("stage") == "supervision" or row.get("supervision_wait"):
            supervision.append(
                {
                    k: row[k]
                    for k in ("id", "councils", "supervision_wait", "advisory", "skip", "reserved")
                    if k in row
                }
            )
    return {
        "unverified_handoffs": list(handoffs(state)),
        "unintegrated_postdocs": [a for r in runs for a in r.get("unfinished_attempts", [])],
        "astra_openings": sum("opening" in r.get("paid_slots", []) for r in runs),
        "astra_followups": sum(r.get("professor_calls", 0) for r in runs),
        "escalations": [{"run": r["id"], **r["escalation"]} for r in runs if r.get("escalation")],
        "stage_timing": [
            {"run": r["id"], "stage": r["stage"], **r["timing"]} for r in runs if r.get("timing")
        ],
        "pending_consultations": pending,
        "nominations": nominations,
        "supervision": supervision,
    }


def route_counts(runs, tasks):
    from .erdos_agenda import PRIORITIES

    counts = dict.fromkeys(PRIORITIES, 0)
    for r in runs:
        if not r.get("math") or not r.get("done"):
            continue
        key = r["math"]["obligation"]
        if key == "opening-crux":
            key = PRIORITIES[0]
        elif tasks.get(key, {}).get("task", {}).get("id") == "signed-high-conductor-packets":
            key = PRIORITIES[2]
        if key in counts:
            counts[key] += 1
    return counts


def overview(state):
    tasks = {
        k: load(v, state.get("threads"), i).model_dump()
        for i, (k, v) in enumerate(state.get("tasks", {}).items())
    }
    runs = state["runs"]
    priority = next(
        (
            r["assignment"]
            for r in reversed(runs)
            if not r.get("done") and r.get("assignment") in tasks
        ),
        None,
    )
    if not priority and state.get("config", {}).get("closure_first") and not state.get("candidate"):
        priority = next((k for k, t in tasks.items() if t["queue"] == "active"), None)
    active = tasks.get(priority, {})
    issues = [{"run": r["id"], **issue} for r in runs for issue in r.get("call_issues", [])]
    blocked = [
        {"run": r["id"], "tasks": r["coverage_errors"]} for r in runs if r.get("coverage_errors")
    ]
    candidate = state.get("candidate")
    outstanding = [t for t in tasks.values() if t["mathematical_disposition"] == "open"]
    routing = Counter(
        "blocked"
        if t["work_state"] == "blocked"
        else "deferred"
        if t["triage"] == "deferred"
        else "needs_triage"
        if t["triage"]
        else t["queue"]
        for t in outstanding
    )
    return {
        **expert_progress(state),
        "recovered_proposals": state.get("recovered_proposals", {}),
        "target": council.ERDOS_200,
        "theorem_status": "candidate awaiting human verification" if candidate else "unresolved",
        "strongest_supported": FLOOR,
        "first_unresolved_implication": GAP,
        "priority": {
            "id": priority,
            "owner": active.get("owner"),
            "scope": active.get("scope"),
            "next_test": active.get("next_test"),
        }
        if active
        else None,
        "task_funnel": {k: Counter(t[k] for t in tasks.values()) for k in (*AXES, "queue")},
        "open_task_routing": routing,
        "mathematical_work": {
            "principal_routes": route_counts(runs, tasks)
            if state.get("config", {}).get("expert_protocol")
            else {},
            "current_tests": [
                {k: r[k] for k in ("id", "obligation", "math_mode", "priority")}
                for r in runs
                if r.get("priority") and not r.get("done")
            ],
            "modes": Counter(r["math"]["mode"] for r in runs if r.get("math")),
            "author_claims_unverified": Counter(
                r["math"]["author_claim"] for r in runs if r.get("math")
            ),
            "scoped_lemma_passes": sum(bool(r.get("math", {}).get("lemma_pass")) for r in runs),
            "open_attempted": sum(bool(t["attempts"]) for t in outstanding),
            "open_unattempted": sum(not t["attempts"] for t in outstanding),
        },
        "call_issues": issues,
        "coverage_errors": blocked,
        "unknown_billing": [
            {"run": r["id"], "slot": slot}
            for r in runs
            for slot in r.get("paid_slots", [])
            if slot not in r.get("confirmed", {})
        ],
        "latest_complete_candidate": next(
            (r["latest_complete"] for r in reversed(runs) if r.get("latest_complete")), candidate
        ),
        "full_candidates": int(bool(candidate)),
        "returned_calls": sum(r.get("returned_calls", 0) for r in runs),
        "provider_tokens": {
            k: sum(p[k] for r in runs for p in r.get("models", {}).values())
            for k in ("input", "output", "missing_usage")
        },
        "estimated_openai_usd": sum(
            p["estimated_usd"] for r in runs for p in r.get("models", {}).values()
        ),
        "project_charges_usd": None,
        "team_usage": None,
        "assignments": tasks,
    }


def headline(state):
    front = overview(state)
    priority = front["priority"]
    stats = front["task_funnel"]
    lines = [
        f"**Theorem status** · {front['theorem_status']}",
        f"**Astra dispatches** · {front['astra_openings']} opening · {front['astra_followups']} follow-up",
        (
            f"**Established** · {FLOOR['statement']} for {FLOOR['quantifiers']}. "
            f"{FLOOR['proof']} ({FLOOR['source']})"
        ),
        "**Open implication** · " + GAP,
        f"**Active priority** · {priority['id']} · {priority['owner']} · {priority['scope']}"
        if priority
        else "**Active priority** · "
        + (
            next((t["obligation"] for t in front["mathematical_work"]["current_tests"]), None)
            or "none assigned"
        ),
    ]
    if priority and state.get("config", {}).get("closure_first"):
        lines.append("**Test this assignment** · " + priority["next_test"])
    if front["unverified_handoffs"]:
        last = front["unverified_handoffs"][-1]
        lines.extend(
            [
                f"**Latest unverified handoff** · {last['run']} · {last['route']} · {last['source']}",
                "**Remaining gap** · " + (last.get("gap") or "No explicit gap recorded"),
                "**Next proposed test** · " + last["test"],
            ]
        )
    for gate in front["escalations"]:
        if stopped := gate["first_stop"]:
            reason = stopped.get("decision") if stopped["status"] == "ok" else stopped["status"]
            if stopped["status"] == "over input limit":
                reason += (
                    f" ({stopped['request_bytes']:,} bytes for {stopped['limit_bytes']:,} allowed)"
                )
            lines.append(f"- {gate['run']} · {stopped['slot']} · {reason}")
    for note in front["unintegrated_postdocs"]:
        lines.append(
            f"- Completed Kimi attempt awaiting a joint draft · {note['run']} / "
            f"{note['slot']} · {note['route']} · {note['test']}"
        )
    for axis, counts in stats.items():
        lines.append(
            f"- {axis} · " + (", ".join(f"{k} {n}" for k, n in sorted(counts.items())) or "none")
        )
    if routing := front["open_task_routing"]:
        lines.append(
            "- Open assignments by eligibility · "
            + ", ".join(f"{k} {n}" for k, n in sorted(routing.items()))
        )
    work = front["mathematical_work"]
    if work["principal_routes"]:
        lines.append(
            "- Principal routes, completed councils · "
            + ", ".join(f"{k} {v}" for k, v in work["principal_routes"].items())
        )
    for pending in front["pending_consultations"]:
        lines.append(
            f"- Qualified Astra consultation pending · {pending['run']} · {pending['reason']}"
        )
    for event in front["supervision"]:
        if decision := event.get("advisory"):
            lines.append(
                f"- Sol advice · {event['id']} · {decision['priority']} · {decision['test']}"
            )
        else:
            lines.append(
                f"- Sol supervision · {event['id']} · {event.get('skip') or event.get('supervision_wait') or 'in progress'}"
            )
    for test in work["current_tests"]:
        lines.append(f"- {test['math_mode']} · {test['obligation']} · {test['priority']}")
    if work["modes"]:
        lines.append(
            f"- Open Professor tasks · {work['open_attempted']} attempted · "
            f"{work['open_unattempted']} unattempted · "
            f"{work['scoped_lemma_passes']} scoped lemma passes across all councils"
        )
        for label, field in (
            ("Council priorities", "modes"),
            ("Unverified author claims", "author_claims_unverified"),
        ):
            lines.append(f"- {label} · " + ", ".join(f"{k} {v}" for k, v in work[field].items()))
    lines.append(f"**Latest complete manuscript** · {front['latest_complete_candidate'] or 'none'}")
    counts = Counter(i["status"] for i in front["call_issues"])
    lines.append(
        "**Dispatch issues** · "
        + (", ".join(f"{k} {n}" for k, n in sorted(counts.items())) or "none")
    )
    lines.extend(
        f"- {i['run']} / {i['slot']} · {i['status']} · {i.get('error') or 'check receipt'}"
        for i in front["call_issues"]
    )
    lines.extend(
        f"- {i['run']} · missing task coverage for {', '.join(i['tasks'])}"
        for i in front["coverage_errors"]
    )
    charges = [v for r in state["runs"] for v in r.get("confirmed", {}).values()]
    lines.extend(
        [
            f"**Returned usable calls** · {front['returned_calls']}",
            f"**Provider-reported tokens** · {front['provider_tokens']}",
            f"**Local OpenAI estimate from available usage** · USD {front['estimated_openai_usd']:.6f}",
            f"**OpenAI reservations** · USD {sum(r.get('reserved', 0) for r in state['runs']):.6f}",
            "**Provider-confirmed OpenAI charges** · "
            + (f"USD {sum(charges):.6f}" if charges else "unknown")
            + f" · {len(front['unknown_billing'])} unconfirmed",
            "**Project charges** · unknown",
            "**Team usage** · unavailable for project attribution",
        ]
    )
    return lines


def journal_index(log, stage):
    """Reconstruct even an interrupted review from its actual user packet, never a vote count."""
    log.verify()
    versions = {}
    for label, body in log.results().items():
        if not label.startswith(("candidate/", "lemma/", "result/", "assessed/", "work/opening")):
            continue
        if not isinstance(body, dict) or not body.get("text") or label.startswith("work/opening/"):
            continue
        key = digest(body["text"])
        if body.get("sha256", key) != key:
            raise ProblemError("Recorded manuscript digest mismatch")
        intent = body.get("intent", "lemma" if label.startswith("lemma/") else "unknown")
        if label == "work/opening":
            try:
                intent = json.loads(body["text"]).get("intent", "unknown")
            except (ValueError, AttributeError):
                intent = "unknown"
        entry = versions.setdefault(key, {"labels": [], "intent": intent, "reviews": []})
        entry["labels"].append(label)
    calls = []
    for row in log.rows():
        receipt = log.get(row["receipt"]) if row["receipt"] else {}
        record = {
            k: row[k] for k in ("slot", "role", "model", "request", "receipt", "status", "reserve")
        }
        record.update(
            error=receipt.get("error"),
            usage=receipt.get("usage"),
            visible=bool(receipt.get("text", "").strip()),
            actual=receipt.get("actual"),
            started=row["started"],
            finished=row["finished"],
            seconds=row["finished"] - row["started"] if row["finished"] is not None else None,
        )
        request = log.get(row["request"])
        record["effort"] = request.get("reasoning_effort") or request.get("reasoning", {}).get(
            "effort"
        )
        record["input_bytes"] = len(encode(request).encode())
        record["usable"] = (
            row["status"] == "ok" and record["visible"] and record["actual"] == row["model"]
        )
        if row["role"] in ("referee_a", "referee_b") or "/referee_" in row["slot"]:
            packet = blind_packet(log, row) or {}
            body = packet.get("manuscript")
            key = digest(body) if isinstance(body, str) else None
            record.update(manuscript=key, packet=digest(packet), matched=False)
            if (
                key
                and packet.get("original") == council.ERDOS_200
                and row["status"] == "ok"
                and record["visible"]
                and receipt.get("actual") == row["model"]
            ):
                role = row["slot"].split("/")[-1]
                review = {
                    "slot": row["slot"],
                    "family": family(row["model"]),
                    "receipt": row["receipt"],
                    "packet": digest(packet),
                    "manuscript": key,
                }
                text = receipt["text"]
                raw_vote = re.search(r"(?m)^VERDICT:\s*(PASS|GAP|INVALID|UNCERTAIN)\b", text)
                if raw_vote:
                    review["declared_verdict"] = raw_vote[1].lower()
                if stage == "opening":
                    from .proof_packet import Report, parse_packet

                    try:
                        review["verdict"] = parse_packet(Report, text).verdict
                    except ValueError:
                        review["verdict"] = "unparseable"
                else:
                    if "scope_test" in packet:
                        review["acceptance"], text = split_decision(text)
                    report = parse_review(
                        text,
                        council.ERDOS_200,
                        body,
                        role,
                        review["family"],
                        review_format=log.manifest.get("review_format", 1),
                    )
                    review["verdict"] = report.verdict
                if key not in versions:
                    # A dispatch can outlive its council. No finished author checkpoint implied.
                    versions[key] = {
                        "labels": ["dispatch only"],
                        "intent": "uncheckpointed",
                        "reviews": [],
                    }
                versions[key]["reviews"].append(review)
                record["matched"] = True
        calls.append(record)
    return {
        "run": log.id,
        "stage": stage,
        "manifest": digest(log.manifest),
        "calls": calls,
        "candidates": versions,
        "statuses": Counter(c["status"] for c in calls),
        "undelivered": [
            {"slot": label.removeprefix("context/"), **log.get(artifact), "at": at}
            for label, artifact, at in log.db.execute(
                "SELECT label,artifact,at FROM checkpoints WHERE label LIKE 'context/%' ORDER BY at"
            )
            if log.get(artifact).get("fits") is False
        ],
    }


def rebuild(cid):
    from .autonomous import ROOT
    from .director import dashboard
    from .reconciliation import refresh

    if not re.fullmatch("[a-f0-9]{16}", cid) or not (ROOT / cid / "state.json").is_file():
        raise ProblemError("Unknown campaign")
    raw = (ROOT / cid / "state.json").read_bytes()
    state = json.loads(raw)
    if not state["config"].get("institution"):
        raise ProblemError("Expected a continuous Erdős campaign")
    runs = []
    for item in state["runs"]:
        with closing(Journal(item["id"], readonly=True)) as log:
            index = journal_index(log, item["stage"])
            if item.get("digest") != index["manifest"]:
                raise ProblemError("Campaign manifest mismatch")
            item.update(threads.snapshot(state, log))
            result = log.result("result/" + log.manifest["jobs"][0]["id"]) or {}
            intent = result.get("status") or next(
                (v["intent"] for v in index["candidates"].values()), "no draft"
            )
            index["outcome"] = intent if item.get("done") else "unfinished, reconcile dispatches"
            index["assignment"] = item.get("assignment")
            index["reconcile"] = [
                i["slot"]
                for i in item["call_issues"]
                if i["status"] in ("unknown", "pending", "incomplete", "blank")
            ]
            index["errors"] = item["errors"]
            runs.append(index)
    refresh(state)
    report = dashboard(state)
    path = HOME / "audits" / cid
    save(path / "handoffs.json", report["unverified_handoffs"])
    save(
        path / "index.json",
        {
            "campaign": cid,
            "snapshot_sha256": digest(raw),
            "runs": runs,
            "original_tasks": state.get("tasks", {}),
            "dashboard": report,
        },
    )
    lines = [
        "# Frozen campaign audit",
        council.ERDOS_200,
        *headline(state),
        "[Versioned claims, gaps, tests and scoped votes](handoffs.json)",
        (
            "The task snapshot is historical. Dispatch status comes from the verified journals. "
            "Reconcile uncertain outcomes before further work. No request was retried."
        ),
        "## Run evidence",
    ]
    for run in runs:
        lines.append(
            f"- {run['run']} · {run['stage']} · {run['outcome']} · {dict(run['statuses'])}"
        )
        for issue in run["undelivered"]:
            lines.append(
                f"  - Local stop · {issue['slot']} · {issue['request_bytes']:,} bytes "
                f"for {issue['limit_bytes']:,} allowed"
            )
        for key, version in run["candidates"].items():
            votes = ", ".join(
                f"{r['family']} {r['verdict']}"
                + (
                    f" (declared {r['declared_verdict']})"
                    if r.get("declared_verdict", r["verdict"]) != r["verdict"]
                    else ""
                )
                for r in version["reviews"]
            )
            lines.append(f"  - {version['intent']} · {key} · {votes or 'no matched review'}")
    lines += [
        "## Per-request timeline",
        "Times start at the first dispatch. Concurrent durations overlap. A dash means no receipt.",
    ]
    table = [
        "| Start (s) | Duration (s) | Run and seat | Model | Effort | Request bytes | Outcome |",
        "| ---: | ---: | --- | --- | --- | ---: | --- |",
    ]
    calls = sorted(
        ((r["run"], c) for r in runs for c in r["calls"]), key=lambda pair: pair[1]["started"]
    )
    for rid, call in calls:
        elapsed = call["started"] - calls[0][1]["started"]
        duration = "—" if call["seconds"] is None else f"{call['seconds']:.1f}"
        outcome = call["status"]
        if outcome == "ok" and not call["usable"]:
            outcome = "blank" if not call["visible"] else "wrong model"
        table.append(
            f"| {elapsed:.1f} | {duration} | {rid} / {call['slot']} | {call['model']} | "
            f"{call['effort'] or 'default'} | {call['input_bytes']:,} | {outcome} |"
        )
    lines.append("\n".join(table))
    lines.append("## Frozen assignments")
    for key, t in report["assignments"].items():
        lines.append(
            f"- {key} · {t['task']['id']} · {t['work_state']} · {t['review_state']} · "
            f"{t['mathematical_disposition']} · {t['scope']} · Next test — {t['next_test']}"
        )
    write(path / "report.md", "\n\n".join(lines) + "\n")
    return path / "report.md"
