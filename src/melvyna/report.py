"""Private artifacts and a distinct, blinded grading bundle."""

import json
import re
from collections import Counter
from statistics import median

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
    grading = []
    for j in m.get("jobs", []):
        name = j["id"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ProblemError("Invalid job ID")
        res = results.get("worker-recovery/" + name) or results.get(
            "result/" + name, {"status": "pending"}
        )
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
            lines.extend([f"[Initial independent attempts]({name}-routes.md)", ""])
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
        if grading and not pending and grades.is_file():
            from .evaluation import grade

            submitted = json.loads(grades.read_bytes())
            scores = {r["id"]: r["scores"] for r in submitted}
            if len(scores) != len(submitted) or set(scores) != {r["id"] for r in grading}:
                raise ProblemError("Submitted grades no longer match the blind bundle")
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
        if grading and not pending and not template.exists():
            save(template, sorted(grading, key=lambda a: a["id"]))
    save(root / "summary.json", summary)
    save(root / "evidence.json", results)
    write(root / "index.md", "\n".join(lines) + "\n")
    return root / "index.md"
