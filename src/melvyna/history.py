"""Read-only, local retrospective. Never include problem text, model replies or keys."""

import json
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing

from .credentials import ProblemError
from .native import summarize
from .storage import HOME, Journal


def history(home=HOME):
    kinds, roles = defaultdict(Counter), defaultdict(Counter)
    errors, decisions, skipped, native = Counter(), Counter(), Counter(), Counter()
    campaigns = defaultdict(Counter)
    for path in sorted((home / "runs").glob("*/run.db")):
        try:
            with closing(Journal(path.parent.name, home, readonly=True)) as log:
                m = log.manifest
                if m["mode"] != "live":
                    skipped["non_live"] += 1
                    continue
                # Read all relevant artifacts before including this journal in any total.
                calls = [(r, log.get(r["receipt"]) if r["receipt"] else {}) for r in log.rows()]
                outcomes = []
                for j in m.get("jobs", []):
                    if m.get("joint_research") and j is not m["jobs"][0]:
                        continue  # two panels share one manuscript
                    res = log.result("worker-recovery/" + j["id"]) or log.result(
                        "result/" + j["id"]
                    )
                    if m.get("opening_protocol"):
                        outcomes.append(
                            "reviewed"
                            if log.result("reviewed")
                            else "no_candidate"
                            if log.result("campaign/evidence")
                            else "unfinished"
                        )
                    else:
                        outcomes.append(res["status"] if res else "no_result")
                retry = log.result("professor-retry-reserved")
                if retry:
                    receipt = (log.result("professor-retry-result") or {}).get("receipt") or {}
                    calls.append(
                        (
                            {"status": receipt.get("status", "pending"), "role": "professor_retry"},
                            receipt,
                        )
                    )
                group = kinds["professor_first" if m.get("opening_protocol") else m["kind"]]
                group["journals"] += 1
                group["calls"] += len(calls)
                group.update("result/" + status for status in outcomes)
                for row, receipt in calls:
                    role = roles[row["role"]]
                    role[row["status"]] += 1
                    if error := receipt.get("error"):
                        errors[error] += 1
                    if row["role"] in ("postdoc", "professor", "opening", "author", "repair"):
                        decisions[row["role"] + "/assigned"] += 1
                        if row["status"] == "ok":
                            decisions[row["role"] + "/returned"] += 1
        except (OSError, sqlite3.Error, ProblemError, ValueError, TypeError, KeyError):
            skipped["unreadable"] += 1

    for folder in ("campaigns", "firstproof"):
        for path in (home / folder).glob("*/state.json"):
            try:
                data = json.loads(path.read_bytes())
                counts = campaigns[folder]
                counts["campaigns"] += 1
                if folder == "firstproof":
                    for case in data["cases"].values():
                        counts["assigned_cases"] += 1
                        if not case.get("done"):
                            counts["unfinished_cases"] += 1
                        for arm in case.get("arms", {}).values():
                            counts["arm/" + arm["status"]] += 1
                else:
                    counts.update(
                        "task/" + (task.get("mathematical_disposition") or task["status"])
                        for task in data.get("tasks", {}).values()
                    )
            except (OSError, ValueError, TypeError, KeyError):
                skipped["unreadable_state"] += 1

    for path in (home / "native").glob("*/inputs.json"):
        native["trials"] += 1
        if not (path.parent / "project.json").is_file():
            native["project_unconfirmed"] += 1
        try:
            native["requested_branches"] += len(json.loads(path.read_bytes()))
            for file in path.parent.glob("[0-9].json"):
                row = json.loads(file.read_bytes())
                summary = summarize(row["records"])
                native["recorded_branches"] += 1
                native["status/" + row["status"]] += 1
                if summary["reported_swarms"]:
                    native["reported_start"] += 1
                if row["status"] in ("coordinator_answer", "coordinator_only", "swarm_answer"):
                    native[
                        "answer_with_swarm"
                        if summary["swarm_completed"]
                        else "answer_without_confirmed_swarm"
                    ] += 1
        except (OSError, ValueError, TypeError, KeyError):
            skipped["unreadable_native"] += 1
    return {
        "scope": "Local live journals. Campaign and native counts overlap runs. No grades inferred.",
        "journals": sum(group["journals"] for group in kinds.values()),
        "attempts": sum(group["calls"] for group in kinds.values()),
        "statuses": sum(roles.values(), Counter()),
        "errors": errors,
        "by_workflow": kinds,
        "by_role": roles,
        "handoffs": decisions,
        "campaigns": campaigns,
        "native": native,
        "excluded": skipped,
    }
