"""Private artifacts and a distinct, blinded grading bundle."""

import json
import re
import time
from collections import Counter
from statistics import median

from .context import restore_input
from .credentials import ProblemError
from .providers import COUNCIL
from .storage import HOME, Journal, digest, save, write


def local_usage(home=HOME):
    """Summarize live receipts only. Project traffic outside this checkout is unknown."""
    result = {
        "scope": "local live receipts only",
        "attempts": 0,
        "known_input": 0,
        "known_output": 0,
        "usage_missing": 0,
        "models": {},
        "runs": {},
    }
    latencies = {}
    for path in sorted((home / "runs").glob("*/run.db")):
        log = Journal(path.parent.name, home)
        try:
            if log.manifest["mode"] != "live":
                continue
            summary = usage_summary(log)
            result["runs"][log.id] = {
                "kind": log.manifest["kind"],
                "attempts": summary["attempts"],
                "statuses": summary["statuses"],
                "limit": log.limits["calls"],
            }
            calls = list(summary["calls"])
            if log.result("professor-retry-reserved"):
                from .providers import PROFESSOR

                retry = (log.result("professor-retry-result") or {}).get("receipt", {})
                calls.append(
                    {
                        "model": PROFESSOR,
                        "status": retry.get("status", "pending"),
                        "usage": retry.get("usage"),
                        "seconds": None,
                    }
                )
                result["runs"][log.id]["separate_professor_retry"] = calls[-1]["status"]
            for row in calls:
                name = row["model"]
                u = row["usage"] or {}
                t_in = u.get("prompt_tokens", u.get("input_tokens"))
                t_out = u.get("completion_tokens", u.get("output_tokens"))
                group = result["models"].setdefault(
                    name,
                    {
                        "attempts": 0,
                        "known_input": 0,
                        "known_output": 0,
                        "usage_missing": 0,
                        "completed": 0,
                        "pending": 0,
                    },
                )
                for bucket in (result, group):
                    bucket["attempts"] += 1
                    if type(t_in) is int:
                        bucket["known_input"] += t_in
                    if type(t_out) is int:
                        bucket["known_output"] += t_out
                    if type(t_in) is not int or type(t_out) is not int:
                        bucket["usage_missing"] += 1
                if error := row.get("error"):
                    errors = group.setdefault("errors", {})
                    errors[error] = errors.get(error, 0) + 1
                group["completed"] += int(row["status"] == "ok")
                group["pending"] += int(row["status"] == "pending")
                if row["status"] in {"ok", "incomplete"} and row["seconds"] is not None:
                    latencies.setdefault(name, []).append(row["seconds"])
        finally:
            log.close()
    for name, group in result["models"].items():
        group["median_generation_seconds"] = (
            round(median(latencies[name]), 2) if name in latencies else None
        )
    return result


def usage_summary(log):
    counts = Counter()
    missing = Counter()
    rows = []
    by_model = {}
    for row in log.rows():
        model = by_model.setdefault(
            row["model"], {"attempts": 0, "statuses": {}, "known_tokens": {}}
        )
        model["attempts"] += 1
        model["statuses"][row["status"]] = model["statuses"].get(row["status"], 0) + 1
        receipt = log.get(row["receipt"]) if row["receipt"] else {}
        usage = receipt.get("usage") or {}
        fields = {
            "input": usage.get("prompt_tokens", usage.get("input_tokens")),
            "output": usage.get("completion_tokens", usage.get("output_tokens")),
            "cache": (
                usage.get("prompt_tokens_details") or usage.get("input_tokens_details") or {}
            ).get("cached_tokens"),
            "reasoning": usage.get(
                "reasoning_tokens",
                (
                    usage.get("completion_tokens_details")
                    or usage.get("output_tokens_details")
                    or {}
                ).get("reasoning_tokens"),
            ),
        }
        for key, value in fields.items():
            if type(value) is int:
                counts[key] += value
                model["known_tokens"][key] = model["known_tokens"].get(key, 0) + value
            else:
                missing[key] += 1
        rows.append(
            {
                **row,
                "usage": usage or None,
                "actual": receipt.get("actual"),
                "finish_reason": receipt.get("finish_reason"),
                "error": receipt.get("error"),
                "http_status": receipt.get("http_status"),
                "retry_after": receipt.get("retry_after"),
                "seconds": round(row["finished"] - row["started"], 3) if row["finished"] else None,
            }
        )
    duration = None
    groups = {}
    for row in rows:
        group = groups.setdefault((row["role"], row["model"]), [])
        group.append(row)
    role_stats = []
    for (role, model_id), calls in sorted(groups.items()):
        times = [r["seconds"] for r in calls if r["seconds"] is not None]
        role_stats.append(
            {
                "role": role,
                "model": model_id,
                "attempts": len(calls),
                "completed": sum(r["status"] == "ok" for r in calls),
                "median_seconds": round(median(times), 2) if times else None,
            }
        )
    if rows and all(r["finished"] for r in rows):
        duration = round(max(r["finished"] for r in rows) - min(r["started"] for r in rows), 2)
    return {
        "attempts": len(rows),
        "known_tokens": dict(counts),
        "missing_counts": dict(missing),
        "workers": by_model,
        "by_role": role_stats,
        "dispatch_span_seconds": duration,
        "statuses": dict(Counter(r["status"] for r in rows)),
        "calls": rows,
        "usd": None if rows and log.manifest["mode"] == "live" else 0,
    }


def working_notes(log, name):
    """Recover visible fragments without upgrading any review or run status."""
    notes = []
    for row in log.rows():
        if not row["slot"].startswith(name + "/") or not row["receipt"]:
            continue
        r = log.get(row["receipt"])
        if not r["text"].strip() or not (
            r["status"] == "ok" or (r["status"] == "incomplete" and r["error"] == "truncated")
        ):
            continue
        flag = " · unfinished" if r["status"] == "incomplete" else ""
        notes.append(f"## {row['slot']}{flag}\n\n{r['text']}")
    if not notes:
        return ""
    return (
        "# Unreviewed working notes\n\nThese contributions may build on one another or disagree. No complete manuscript is available.\n\n"
        + "\n\n".join(notes)
    )


def progress(log):
    """Read a live journal without writing reports, replaying calls or using keys."""
    rows = log.rows()
    cap = log.limits
    lines = [
        (
            f"{log.id}  {len(rows)}/{cap['calls']} dispatched  "
            f"{sum(r['role'] in ('opening', 'professor', 'astra') for r in rows)} Professor  "
            f"{sum(r['reserve'] for r in rows):.2f} USD reserved"
        )
    ]
    for row in rows:
        r = log.get(row["receipt"]) if row["receipt"] else {}
        seconds = (row["finished"] or time.time()) - row["started"]
        state = r.get("error") or row["status"]
        lines.append(
            f"{row['slot']:<42} {row['model'].split('/')[-1]:<24} {state:<20} {seconds:.0f}s"
        )
    for job in log.manifest.get("jobs", []):
        result = log.result("result/" + job["id"])
        if result:
            lines.append(f"{job['id']}  {result['status']}  {result.get('interruption', '')}")
    for key, value in log.results().items():
        if key.startswith("diagnosis") and "state" in value:
            lines.append(f"{key}  {value['state']}")
    return "\n".join(lines)


def exchange_report(log, root, name, results, entry):
    """Expose the mathematics by role, separate from the blind manuscript."""
    parts = []
    for row in log.rows():
        if (
            not row["slot"].startswith(name + "/")
            or not row["receipt"]
            or row["role"] not in {"postdoc", "build", "test", "reconstruct", "skeptic", "sol"}
        ):
            continue
        if row["slot"] == name + "/skeptic":
            continue
        reply = log.get(row["receipt"])
        parts.extend(
            [f"## {row['slot']} · {row['model']}", "", reply["error"] or reply["status"], ""]
        )
        if reply["status"] == "ok" or (
            reply["status"] == "incomplete" and reply["error"] == "truncated"
        ):
            parts.extend([reply["text"], ""])
    links = []
    if parts:
        filename = name + "-exchange.md"
        write(
            root / filename,
            "\n".join(["# Mathematical contributions awaiting verification", "", *parts]),
        )
        links.extend([f"[Postdoc and student contributions]({filename})", ""])
        entry["exchange"] = filename
    for wave in range(1, log.manifest.get("professor_waves", 1) + 1):
        key = f"consultation/wave-{wave}"
        if error := results.get(key + "/error"):
            links.extend(
                [f"Consultation {wave} ended with {error['error'] or error['status']}.", ""]
            )
        if recovery := results.get(f"recovery/{wave}"):
            save(root / f"recovery-{wave}.json", recovery)
            links.extend([f"[Worker recovery and narrowed question](recovery-{wave}.json)", ""])
            if recovery["requires_reconciliation"]:
                links.extend(["Reconcile this paid request before any new consultation.", ""])
        if record := results.get(f"integration/{wave}"):
            entry.setdefault("integration", {})[str(wave)] = record
            links.extend(
                [
                    f"Wave {wave} ({record['origin']}) - next question",
                    "",
                    record["next_question"] or "No narrower question supplied.",
                    "",
                ]
            )
            if not record["advance"]:
                links.extend(
                    [
                        "Further consultation blocked. Check task coverage, receipts and the postdoc diagnosis.",
                        "",
                    ]
                )
        if brief := results.get(key + "/tasks"):
            filename = f"feedback-{wave}.md"
            body = [f"# Unverified mathematical feedback · wave {wave}", "", brief["summary"], ""]
            expected = {k: v for k, v in brief.items() if k != "output_cap"}
            recipients = []
            for row in log.rows():
                if row["role"] not in {
                    "reconstruct",
                    "skeptic",
                    "postdoc",
                    "author",
                    "sol",
                    "repair",
                }:
                    continue
                request = log.get(row["request"])
                packet = (
                    restore_input(request["input"])
                    if row["role"] == "sol"
                    else json.loads(request["messages"][-1]["content"])
                )
                if packet.get("task_list") == expected:
                    recipients.append(row["slot"])
            entry.setdefault("feedback_recipients", {})[str(wave)] = recipients
            if recipients:
                body.extend(
                    [
                        "## Requests containing the complete brief",
                        "",
                        *[f"- {slot}" for slot in recipients],
                        "",
                    ]
                )
            for label, value in brief.get("feedback", {}).items():
                body.extend(["## " + label.replace("_", " ").capitalize(), "", value, ""])
            for task in brief["tasks"]:
                body.extend(
                    [
                        f"## {task['id']}",
                        "",
                        task["question"],
                        "",
                        task["why_decisive"],
                        "",
                        task["expected_evidence"],
                        "",
                    ]
                )
            write(root / filename, "\n".join(body))
            entry.setdefault("feedback", []).append(filename)
            links.extend([f"[Professor feedback and assignments, wave {wave}]({filename})", ""])
    return links


def export(log):
    log.verify()
    root = log.path / "report"
    m = log.manifest
    usage = usage_summary(log)
    results = log.results()
    summary = {
        "run": log.id,
        "manifest": digest(m),
        "kind": m["kind"],
        "mode": m["mode"],
        "usage": usage,
        "jobs": {},
    }
    lines = [
        "# Research record",
        "",
        f"Run {log.id} · {m['kind']} · {m['mode']}",
        "",
        f"Dispatches {usage['attempts']} of {log.limits['calls']}. "
        + ("No external calls." if m["mode"] == "scripted" else "Actual monetary cost unknown."),
        "",
        "[Frozen inputs](../manifest.json) · [Evidence](evidence.json) · [Usage and outcomes](summary.json)",
        "",
        "The reports below are workflow outcomes. Human mathematical assessment is separate.",
        "",
    ]
    if m["kind"] == "erdos-five":
        from .five_report import export as five_report

        return five_report(log, root, summary, results)
    if m["kind"] == "standalone":
        from .standalone import export as standalone_report

        return standalone_report(log, root, summary, lines)
    if m["kind"] == "sol_supervision":
        summary["advisory"] = results.get("advisory")
        save(root / "summary.json", summary)
        save(root / "evidence.json", results)
        lines.append("Advisory only. No review or disposition.")
        for row in log.rows():
            receipt = log.get(row["receipt"]) if row["receipt"] else {}
            lines.extend([f"## {row['slot']} · {row['status']}", receipt.get("text", "")])
        write(root / "index.md", "\n\n".join(lines) + "\n")
        return root / "index.md"
    if m.get("opening_protocol"):
        summary["reviewed_candidate"] = results.get("reviewed")
        save(root / "summary.json", summary)
        save(root / "evidence.json", results)
        body = results.get("campaign/evidence") or (
            m["jobs"][0]["problem"] + "\n\nUnfinished. Use campaign resume."
        )
        write(root / "index.md", body)
        return root / "index.md"
    if m.get("solution"):
        from .solution import eligible

    if m.get("solution") and m["kind"] != "pilot":
        job = m["jobs"][0]
        res = results.get("result/" + job["id"], {})
        ready = eligible(res, job["problem"])
        if ready:
            outcome = f"[Full {res['intent']} candidate]({job['id']}.md). Two independent passes. Mathematical verification pending."
        elif not res:
            outcome = "Unfinished. No reviewed solution yet."
        elif res.get("interruption") or res.get("status") == "blocked":
            outcome = "Blocked before a full solution could be verified."
        else:
            outcome = "Unsolved. No complete argument passed both reviews."
        lines[2:2] = [
            "## Original question",
            "",
            job["problem"],
            "",
            outcome,
            "",
            "## Run details",
            "",
        ]
        summary["full_candidate"] = res.get("sha256") if ready else None
    notes = [entry for key, entry in results.items() if key.startswith("memory/")]
    if notes:
        assignments = {
            key.removeprefix("reassignment/"): item
            for key, item in results.items()
            if key.startswith("reassignment/")
        }
        save(root / "memory.json", {"contributions": notes, "reassignments": assignments})
        summary["memory"] = {
            "notes": len(notes),
            "duplicates": sum(bool(n["duplicate_of"]) for n in notes),
            "reassignments": len(assignments),
        }
        lines.extend(
            [
                "[Complete mathematical notes, credit and reassignments](memory.json)",
                "",
                (
                    f"{len(notes)} notes, {len(assignments)} redirected assignments. "
                    "Supplied IDs record exposure. Uses are contributor-reported dependencies."
                ),
                "",
            ]
        )
    if error := results.get("handoff_error"):
        summary["handoff_error"] = error
        lines.extend([error["error"] + ". Further exchange stopped.", ""])
    if m.get("sol"):
        summary["sol"] = {
            "reserved_usd": sum(r["reserve"] for r in usage["calls"] if r["role"] == "sol"),
            "calls": sum(r["role"] == "sol" for r in usage["calls"]),
        }
    for row in usage["calls"]:
        if row["role"] not in ("professor", "sol", "opening") or row["status"] == "ok":
            continue
        receipt = log.get(row["receipt"]) if row["receipt"] else {}
        summary.setdefault("incomplete_openai", []).append(
            {
                "slot": row["slot"],
                "request_id": receipt.get("request_id"),
                "usage": row["usage"],
                "reserved_usd": row["reserve"],
                "status": row["status"],
                "error": row["error"],
            }
        )
        if receipt.get("text"):
            filename = row["slot"].replace("/", "-") + "-fragment.md"
            write(root / filename, receipt["text"])
            lines.extend(
                [f"[Incomplete {row['role']} output, excluded from findings]({filename})", ""]
            )
    if reservation := results.get("professor-retry-reserved"):
        retry = results.get("professor-retry-result", {})
        receipt = retry.get("receipt", {})
        status = receipt.get("status", "pending or unconfirmed")
        summary["professor_retry"] = {
            **reservation,
            **{k: v for k, v in retry.items() if k != "receipt"},
            "status": status,
            "usage": receipt.get("usage"),
            "error": receipt.get("error"),
        }
        lines.extend(
            [
                "## Separately authorized Professor retry",
                "",
                f"Outside the original dispatch count. Cap ${reservation['cap_usd']:.2f}, reserved ${reservation['reserve']:.2f}. Outcome {status}.",
                "",
            ]
        )
        if retry.get("code") or receipt.get("error"):
            lines.extend([f"Provider error {retry.get('code') or receipt['error']}.", ""])
        if receipt.get("text"):
            write(root / "professor-retry.md", receipt["text"])
            lines.extend(["[Professor response, unreviewed](professor-retry.md)", ""])
    if m["kind"] in ("council100", COUNCIL):
        if brief := m.get("professor_brief"):
            save(root / "professor-tasks.json", brief)
            summary["professor_source"] = brief["parent"]
            lines.extend(
                [
                    f"[Professor assignments](professor-tasks.json) from [research run {brief['parent']}](../../{brief['parent']}/report/index.md). These proposals require independent checks.",
                    "",
                ]
            )
        if child := results.get("continuation"):
            lines.extend(
                [
                    f"Continued in [{child['id']}](../../{child['id']}/report/index.md) with at most {child['calls']} further calls.",
                    "",
                ]
            )
        if parent := m.get("parent"):
            lines.extend(
                [
                    f"Continues [{parent}](../../{parent}/report/index.md). Counts here cover this continuation only.",
                    "",
                ]
            )
        assignments = results.get("assignments", {})
        summary["assignments"] = assignments
        if m.get("students"):
            stages = {key: Counter() for key in ("Students", "Postdocs", "Blind reviews")}
            actual = {r["slot"]: r for r in usage["calls"]}
            for panel, seats in assignments.items():
                for role in seats:
                    group = (
                        "Postdocs"
                        if role == "postdoc"
                        else "Blind reviews"
                        if role.startswith("referee_")
                        else "Students"
                    )
                    counts = stages[group]
                    counts["planned"] += 1
                    if row := actual.get(f"{panel}/{role}"):
                        counts["dispatched"] += 1
                        counts["complete"] += int(row["status"] == "ok")
            summary["stages"] = stages
            lines.extend(
                [
                    "## Assignment coverage",
                    "",
                    "| Group | Planned | Dispatched | Complete |",
                    "| --- | ---: | ---: | ---: |",
                ]
            )
            for group, counts in stages.items():
                lines.append(
                    f"| {group} | {counts['planned']} | {counts['dispatched']} | {counts['complete']} |"
                )
            lines.append("")
        if search := results.get("arxiv/council"):
            save(root / "council-arxiv.json", search)
            summary["arxiv"] = {
                "status": search["status"],
                "count": len(search["leads"]),
                "sha256": digest(search),
            }
            lines.extend(
                [
                    f"[Council literature search](council-arxiv.json) - {search['status']}, {len(search['leads'])} unverified leads.",
                    "",
                ]
            )
        if m["kind"] == COUNCIL:
            dispatched = {r["slot"]: r for r in usage["calls"]}
            rotation = {}
            for panel_id, seats in assignments.items():
                for role, mid in seats.items():
                    slot = f"{panel_id}/{role}"
                    seat = results.get("seat/" + slot, {})
                    group = rotation.setdefault(mid, Counter())
                    group["assigned"] += 1
                    group["dispatched"] += int(slot in dispatched)
                    group["completed"] += int(seat.get("status") == "ok")
                    group["paused"] += int(seat.get("error") == "paused")
                    status = dispatched.get(slot, {}).get("http_status")
                    for code in (502, 503, 504):
                        group[f"http_{code}"] += int(status == code)
            summary["rotation"] = rotation
            lines.extend(
                [
                    "## Rotation",
                    "",
                    "| Model | Assigned | Dispatched | Complete | Skipped during cooldown | HTTP 502 | HTTP 503 | HTTP 504 |",
                    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for mid, counts in rotation.items():
                lines.append(
                    f"| {mid} | {counts['assigned']} | {counts['dispatched']} | {counts['completed']} | {counts['paused']} | "
                    f"{counts['http_502']} | {counts['http_503']} | {counts['http_504']} |"
                )
            lines.append("")
        if matched := results.get("matched"):
            from .providers import ROSTER

            summary["matched"] = matched
            primary = m["pool"][0]
            counts = Counter(
                (row[primary] == "ok", row[ROSTER["inkling"]] == "ok") for row in matched
            )
            lines.extend(
                [
                    "## Identical specialist prompts",
                    "",
                    f"Both answered {counts[True, True]}/{len(matched)}. {primary} only {counts[True, False]}. Inkling only {counts[False, True]}. Neither {counts[False, False]}. Only complete pairs support paired grading. See summary.json for missingness.",
                    "",
                ]
            )
        lines.extend(
            [
                "## Council overview",
                "",
                m["policy"],
                "",
                "| Panel | Case | Focus | Author | Completed seats | Draft | Review verdicts |",
                "| --- | --- | --- | --- | ---: | --- | --- |",
            ]
        )
        for job in m["jobs"]:
            name = job["id"]
            panel = results.get("result/" + name, {})
            seats = assignments.get(name, {})
            count = sum(
                results.get(f"seat/{name}/{role}", {}).get("status") == "ok" for role in seats
            )
            author = seats.get("author", "pending").split("/")[-1]
            verdicts = ", ".join(r["verdict"] for r in panel.get("review", [])) or "—"
            lines.append(
                f"| [{name}](#{name}) | {job['case']} | {job['focus']} | {author} | {count}/{len(seats)} | {panel.get('status', 'pending')} | {verdicts} |"
            )
        lines.append("")
    if rows := usage["calls"]:
        if m["mode"] == "live":
            lines.extend(
                [
                    "## Role performance",
                    "",
                    "Completion counts responses with visible final text. Correctness is assessed separately.",
                    "",
                    "| Role | Model | Completed / attempted | Median seconds |",
                    "| --- | --- | ---: | ---: |",
                ]
            )
            for stats in usage["by_role"]:
                lines.append(
                    f"| {stats['role']} | {stats['model']} | {stats['completed']} / {stats['attempts']} | {stats['median_seconds']} |"
                )
            lines.append("")
        lines.extend(
            [
                "## Dispatches",
                "",
                "| Slot | Requested model | State | Input | Output | Seconds |",
                "| --- | --- | --- | ---: | ---: | ---: |",
            ]
        )
        for row in rows:
            u = row.get("usage") or {}
            status = row["status"] + (" / " + row["error"] if row["error"] else "")
            lines.append(
                f"| {row['slot']} | {row['model']} | {status} | "
                f"{u.get('prompt_tokens', u.get('input_tokens', '?'))} | "
                f"{u.get('completion_tokens', u.get('output_tokens', '?'))} | {row['seconds'] or '—'} |"
            )
        lines.append("")
    if grid := results.get("computation/grid"):
        lines.extend(
            [
                (
                    f"Exact grid check covered {grid['checked']} pairs with {grid['equal']} equalities. "
                    "See the evidence file for every value. This check covers only the integer grid."
                ),
                "",
            ]
        )
    if m["kind"] == "calibration":
        summary["screen"] = results
        lines.extend(
            f"- {k} — {v['status']}, witness check {v['witness_checked']}"
            for k, v in results.items()
        )
    if m["kind"] == "pilot":
        if m.get("scope"):
            lines.extend(["**" + m["scope"] + "**", ""])
            summary["scope"] = m["scope"]
            summary["parent_sha256"] = m["parent_sha256"]
        lines.extend(
            [
                m["comparison"],
                "",
                f"Public replay, closed book. Reasoning effort {m.get('effort', 'provider default')}.",
                "",
            ]
        )
        summary.update(comparison=m["comparison"])
    if council := m.get("council_parent"):
        summary["council_parent"] = council["run"]
        lines.extend(
            [
                f"Continued from [council {council['run']}](../../{council['run']}/report/index.md) with {len(council['notes'])} Kimi reports.",
                "",
            ]
        )
    if parent := m.get("workshop_parent"):
        summary["workshop_parent"] = {k: parent[k] for k in ("run", "panel")}
        lines.extend(
            [
                (
                    f"Separate {m['kind']} follow-up to [{parent['panel']}](../../{parent['run']}/report/index.md). "
                    "This run is outside the benchmark."
                ),
                "",
            ]
        )
    if m.get("blocker"):
        state = results.get("diagnosis", {}).get("state", "unavailable")
        mode = m.get("professor_mode", "research") if m.get("allow_openai") else "worker only"
        reserved = sum(row["reserve"] for row in usage["calls"] if row["role"] == "professor")
        summary["consultation"] = {
            "mode": mode,
            "initial_diagnosis": state,
            "reserved_usd": reserved,
        }
        lines.extend(
            [
                (
                    f"Professor policy **{mode}** · initial postdoc decision **{state}** · "
                    f"reserved USD {reserved:.4f}. Charges are unknown."
                ),
                "",
            ]
        )
    if lead := m.get("native_lead"):
        lines += [
            "## Unverified Ultramath contribution",
            "",
            f"Trial {lead['trial']} · {lead['reported_members']} reported members · receipt {lead['receipt']}",
            "",
            "Offered to the synthesis team for testing. Platform activity is outside the direct call count.",
            "",
        ]
    grading = []
    for j in m.get("jobs", []):
        if m.get("joint_research") and m.get("solution") and j is not m["jobs"][0]:
            continue
        name = j["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ProblemError("Invalid job ID")
        res = results.get("worker-recovery/" + name) or results.get(
            "result/" + name, {"status": "pending"}
        )
        if edition := results.get("edition/" + name):
            lines += [
                "### Editorial comparison",
                "",
                edition["decision"],
                "",
                edition["reason"],
                "",
            ]
        if lemma := results.get("lemma/" + name):
            state = "two passes" if lemma["standalone_pass"] else "disputed or incomplete"
            lines += [
                f"### Local lemma only · {state}",
                "",
                lemma["statement"],
                "",
                "Remaining implication",
                "",
                lemma["gap"],
                "",
                "Next test",
                "",
                lemma["test"],
                "",
            ]
            save(root / (name + "-lemma.json"), lemma)
            lines += [f"[Exact derivation and reports]({name}-lemma.json)", ""]
        if synthesis := results.get("synthesis/" + name):
            write(root / (name + "-synthesis.md"), synthesis["note"] or "Synthesis unavailable.")
            lines += [
                (
                    f"[Unverified synthesis]({name}-synthesis.md) · "
                    f"{len(synthesis['included'])} supplied notes, {len(synthesis['omitted'])} omitted."
                ),
                "",
            ]
        if m.get("solution") and not eligible(res, j["problem"]):
            status = res["status"]
            if status not in ("pending", "blocked"):
                status = "blocked" if res.get("interruption") or status == "unreviewed" else "blank"
            summary["jobs"][name] = {
                "status": status,
                "case": j["case"],
                "arm": j["arm"],
                "anonymous_id": None,
                "outcome": res["status"],
                "interruption": res.get("interruption"),
            }
            lines.extend(
                [
                    "## " + name,
                    "",
                    f"Unsolved · **{res['status']}** ({status})",
                    "",
                    j["problem"],
                    "",
                ]
            )
            if res.get("interruption"):
                lines.extend([res["interruption"], ""])
            if res.get("intent") == "partial":
                from .solution import partial_fields

                if fields := partial_fields(
                    res.get("text", ""), flexible=bool(m.get("expert_protocol"))
                ):
                    lines += [
                        "### Best claim offered for inspection",
                        "",
                        fields["BEST"],
                        "",
                        "### Missing implication",
                        "",
                        fields["GAP"],
                        "",
                        "### Next test",
                        "",
                        fields["TEST"],
                        "",
                    ]
            if res.get("text"):
                private = name + "-working.md"
                lines.extend([f"[Unverified attempt and open objections]({private})", ""])
                attempts = ["# Unverified work", "", "No approved manuscript.", ""]
                for i in range(1, m["solution"]["versions"] + 1):
                    assessment = results.get(f"assessed/{name}/{i}")
                    if not assessment:
                        continue
                    attempts += [
                        f"## Version {i} · {assessment['status']}",
                        "",
                        assessment["text"],
                        "",
                    ]
                    for r in assessment["review"]:
                        attempts += [r["verdict"], r["finding"], r["test"], ""]
                if not results.get(f"assessed/{name}/1"):
                    attempts.append(res["text"])
                write(root / private, "\n".join(attempts))
            elif recovered := working_notes(log, name):
                write(root / (name + "-working.md"), recovered)
                lines.extend([f"[Unreviewed notes]({name}-working.md)", ""])
            if m.get("blocker"):
                lines.extend(exchange_report(log, root, name, results, summary["jobs"][name]))
            continue
        text = res.get("text", "")
        code = digest([log.id, name])[:12]
        entry = {
            "status": res["status"],
            "anonymous_id": code,
            "case": j["case"],
            "arm": j["arm"],
            "sha256": digest(text) if text else None,
            "interruption": res.get("interruption"),
            "intent": res.get("intent"),
        }
        summary["jobs"][name] = entry
        lines.extend(["## " + name, "", f"Disposition **{res['status']}**", "", j["problem"], ""])
        if m.get("suite") == "firstproof-workshop" or m.get("blocker"):
            lines.extend(exchange_report(log, root, name, results, entry))
        if m["kind"] in ("council100", COUNCIL):
            entry.update(
                focus=j["focus"],
                independent_pair=res.get("independent_pair", False),
                notes_used=res.get("notes_used", []),
                verdicts=[r["verdict"] for r in res.get("review", [])],
            )
            seats = summary["assignments"].get(name, {})
            notes = [
                "# " + j["focus"],
                "",
                "The supplied notes may include labelled excerpts and unfinished leads. The full visible responses follow.",
                "",
            ]
            for role, mid in seats.items():
                record = results.get(f"seat/{name}/{role}", {})
                label = record.get("error") or record.get("status", "pending")
                if role in entry["notes_used"]:
                    label += " · supplied to author"
                notes.extend([f"## {role} · {mid} · {label}", "", record.get("text", ""), ""])
            write(root / (name + "-agents.md"), "\n".join(notes))
            lines.extend([f"[Assignments and contributions]({name}-agents.md)", ""])
        if entry["interruption"]:
            lines.extend(["Interruption — " + entry["interruption"], ""])
        if error := results.get("consultation_error"):
            lines.extend(
                [
                    f"Initial Professor request failed ({error['error'] or error['status']}). No answer from that request was used.",
                    "",
                ]
            )
        if (
            (diagnosis := results.get("diagnosis"))
            and diagnosis.get("postdoc")
            and diagnosis.get("opinion")
        ):
            write(root / "postdoc.md", diagnosis["opinion"])
            lines.extend(
                ["[Kimi Pro mathematical argument and remaining obstruction](postdoc.md)", ""]
            )
        if search := results.get("arxiv/" + name):
            entry["arxiv"] = {
                "status": search["status"],
                "count": len(search["leads"]),
                "error": search.get("error"),
                "sha256": digest(search),
            }
            save(root / (name + "-arxiv.json"), search)
            detail = search.get("error", search["status"])
            lines.extend(
                [
                    f"[arXiv metadata]({name}-arxiv.json) - {detail} - {len(search['leads'])} unverified leads.",
                    "",
                ]
            )
        if study := results.get("literature/" + name):
            entry["literature"] = study["status"]
            save(root / (name + "-literature.json"), study)
            lines.extend(
                [
                    (
                        f"[Literature review]({name}-literature.json) - {study['status']}. "
                        "A match checks only the supplied transcription and hypotheses."
                    ),
                    "",
                ]
            )
        elif (
            m["kind"] == "research"
            and not m.get("quick")
            and not j.get("sources")
            and not j.get("arxiv_query")
        ):
            lines.extend(
                ["No literature supplied. Use --source or --arxiv-query to include a search.", ""]
            )
        if routes := results.get("routes/" + name):
            write(
                root / (name + "-routes.md"),
                "# Approach\n\n"
                + (routes["routes"][0] or "No visible answer")
                + "\n\n# Adversarial test\n\n"
                + (routes["routes"][1] or "No visible answer"),
            )
            label = (
                "Earlier student findings"
                if m.get("workshop_parent")
                else "Initial independent attempts"
            )
            lines.extend([f"[{label}]({name}-routes.md)", ""])
        else:
            # A failed companion request must not bury a completed mathematical attempt.
            for row in usage["calls"]:
                if (
                    row["slot"] not in (name + "/strategy", name + "/skeptic")
                    or row["status"] != "ok"
                ):
                    continue
                attempt = log.get(row["receipt"])["text"]
                filename = name + "-" + row["role"] + ".md"
                write(root / filename, attempt)
                lines.extend([f"[Unreviewed {row['role']} attempt]({filename})", ""])
                entry.setdefault("initial_attempts", {})[row["role"]] = digest(attempt)
        if not text and m["kind"] in ("council100", COUNCIL, "research"):
            recovered = working_notes(log, name)
            if recovered:
                filename = name + "-working.md"
                write(root / filename, recovered)
                entry["working_notes"] = filename
                lines.extend([f"[Unreviewed working notes]({filename})", ""])
        if text:
            lines.extend([f"[Artifact]({name}.md) · SHA-256 \x60{entry['sha256']}\x60", ""])
            write(root / (name + ".md"), text)
            if r"\documentclass" in text:
                write(root / (name + ".tex"), text)
            if m["kind"] == "pilot" and res["status"] != "blocked":
                write(
                    root / "blind" / (code + ".md"),
                    "# Question\n\n" + j["problem"] + "\n\n# Manuscript\n\n" + text,
                )
                grading.append({"id": code, "scores": []})
        stored = res.get("review")
        reviews = stored if isinstance(stored, list) else []
        if stored == "incomplete":
            reviews = [v for k, v in results.items() if k.startswith("review/" + name + "/1/")]
            lines.extend(["Review incomplete. The manuscript cannot be promoted.", ""])
        entry["verdicts"] = [r["verdict"] for r in reviews]
        for review in reviews:
            lines.extend(
                [
                    f"### {review['role']} — {review['verdict']}",
                    "",
                    review["crux"],
                    "",
                    "Finding — " + review["finding"],
                    "",
                    "Next check — " + review["test"],
                    "",
                ]
            )
        if res.get("independent_check"):
            lines.extend(
                [
                    "### Independent check",
                    "",
                    res["independent_check"],
                    "",
                    "Mechanical check — " + res["mechanical"]["status"],
                    "",
                ]
            )
            mech = res["mechanical"]
            if mech.get("source"):
                write(root / (name + ".lean"), mech["source"])
            if mech.get("program"):
                write(root / (name + ".py.txt"), mech["program"])
        if res.get("explanation"):
            lines.extend(
                ["### Explanation and next question (unreviewed)", "", res["explanation"], ""]
            )
        if res.get("explanation_unavailable"):
            lines.extend(["Explanation unavailable — " + res["explanation_unavailable"], ""])
        save(root / (name + ".json"), res)
    if m["kind"] == "pilot":
        pending = any(j["status"] == "pending" for j in summary["jobs"].values())
        state = "in_progress" if pending else "awaiting_grading" if grading else "no_manuscripts"
        grades = root / "human-grades.json"
        ladder = m.get("suite") == "proverbench"
        if not pending and (ladder or (grading and grades.is_file())):
            from .evaluation import grade

            submitted = json.loads(grades.read_bytes()) if grades.is_file() else grading
            scores = {r["id"]: r["scores"] for r in submitted}
            if len(scores) != len(submitted) or set(scores) != {r["id"] for r in grading}:
                raise ProblemError("Submitted grades no longer match the blind bundle")
            if ladder and any(not isinstance(v, list) or len(v) == 1 for v in scores.values()):
                raise ProblemError("Expected two human grades per manuscript or an empty list")
            results_by_arm = grade(
                [
                    {**job, "scores": scores.get(job["anonymous_id"], [])}
                    for job in summary["jobs"].values()
                ]
            )
            if any(scores.values()):
                state = "graded" if all(scores.values()) else "partially_graded"
            save(root / "human-scores.json", results_by_arm)
            summary["human_scores"] = results_by_arm
            lines.extend(["[Human scores and denominators](human-scores.json)", ""])
            if ladder:
                from .ladder import comparison

                paired = comparison(summary["jobs"], results_by_arm, usage["calls"])
                summary["paired"] = paired
                save(root / "paired.json", paired)
                lines += [
                    (
                        f"[Matched results and usage](paired.json) · {paired['scored_pairs']} of "
                        f"{paired['assigned_pairs']} pairs scored. Blanks count as zero."
                    ),
                    "",
                ]
        summary["grading"] = state
        lines.extend(
            [
                "## Evaluation",
                "",
                f"Manuscripts available for human review — {len(grading)}. State — {state}.",
                "",
            ]
        )
        template = root / "blind" / "grading-template.json"
        if (grading or ladder) and not pending and not template.exists():
            save(template, sorted(grading, key=lambda a: a["id"]))
    save(root / "summary.json", summary)
    save(root / "evidence.json", results)
    write(root / "index.md", "\n".join(lines) + "\n")
    return root / "index.md"
