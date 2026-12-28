"""Read-only counts from live dispatches. No inference of mathematical correctness."""

import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from statistics import median

from .credentials import ProblemError
from .domain import parse_review
from .scoped import blind_packet, split_decision
from .storage import HOME, Journal, digest

READERS = {"referee_a", "referee_b"}


def _scope(log, stem, packet):
    if not packet or not packet.get("original") or not packet.get("manuscript"):
        return "other"
    if log.manifest.get("opening_protocol"):
        return "other"  # separate JSON protocol
    if log.manifest["kind"] == "audit":
        return "supplied"
    if stem.endswith(("/lemma", "/lemma-revision")):
        return "lemma"
    draft = log.result("candidate/" + stem) or log.result("result/" + stem) or {}
    if draft.get("text") != packet["manuscript"]:
        return "other"
    if draft.get("intent") == "partial":
        return "declared_partial"
    if draft.get("intent") in ("proof", "disproof"):
        return "claimed_complete"
    return "other"


def _review(log, row, receipt, usable):
    # A retry counts as a dispatch. Only the terminal report enters a pair.
    slot = re.sub(r"/http-retry-\d+$", "", row["slot"])
    stem, _, role = slot.rpartition("/")
    if role != row["role"]:
        return "diagnostic", None
    packet = blind_packet(log, row)
    scope = _scope(log, stem, packet)
    if scope == "other" or not usable:
        return scope, None
    text = receipt["text"]
    if "scope_test" in packet:
        text = split_decision(text)[1]
    family = row["model"].split("/")[0]
    report = parse_review(
        text,
        packet["original"],
        packet["manuscript"],
        role,
        family,
        review_format=log.manifest.get("review_format", 1),
    )
    return scope, (
        stem,
        digest(packet),
        family,
        report.verdict,
        text.strip().startswith("VERDICT: PASS") and report.verdict != "pass",
    )


def _journal(log):
    rows = []
    for row in log.rows():
        receipt = log.get(row["receipt"]) if row["receipt"] else {}
        usable = bool(
            row["status"] == receipt.get("status") == "ok"
            and receipt.get("actual") == row["model"]
            and receipt.get("text", "").strip()
        )
        usage = receipt.get("usage") or {}
        tokens = (
            usage.get("input_tokens", usage.get("prompt_tokens")),
            usage.get("output_tokens", usage.get("completion_tokens")),
        )
        review = _review(log, row, receipt, usable) if row["role"] in READERS else None
        rows.append((row, usable, tokens, review))
    memory = Counter()
    for job in log.manifest.get("jobs", []):
        note = log.result("synthesis/" + job["id"])
        if note and "included" in note:
            memory["joint_packets"] += 1
            memory["included_notes"] += len(note["included"])
            memory["omitted_notes"] += len(note["omitted"])
    for (key,) in log.db.execute("SELECT label FROM checkpoints WHERE label LIKE 'memory/%'"):
        entry = log.result(key)
        if not entry.get("supplied"):
            continue
        memory["notes_with_inputs"] += 1
        if entry.get("uses"):
            memory["citing_inputs"] += 1
        if entry.get("duplicate_of"):
            memory["exact_or_declared_repeats"] += 1
    return rows, memory


def impact(ids=(), home=HOME):
    """Count requests, never silently drop blanks, and compare only matching packets."""
    if len(set(ids)) != len(ids):
        raise ProblemError("Repeated run ID")
    runs = ids or sorted(p.parent.name for p in (home / "runs").glob("*/run.db"))
    counts, handoffs, excluded = Counter(), Counter(), Counter()
    scopes, models, pairs = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    reviewers = defaultdict(lambda: defaultdict(Counter))
    latencies = defaultdict(list)
    for run in runs:
        try:
            with closing(Journal(run, home, readonly=True)) as log:
                if log.manifest["mode"] != "live":
                    excluded["non_live"] += 1
                    continue
                log.verify()
                rows, memory = _journal(log)
        except (
            OSError,
            sqlite3.Error,
            ValueError,
            ProblemError,
            KeyError,
            TypeError,
            AttributeError,
        ):
            excluded["unreadable"] += 1
            continue
        counts["journals"] += 1
        handoffs.update(memory)
        groups = defaultdict(dict)
        for row, usable, tokens, review in rows:
            mid = row["model"]
            counters = [models[mid], counts]
            if review:
                scope, info = review
                counters.extend((scopes[scope], reviewers[scope][mid]))
                if info:
                    stem, packet, family, verdict, downgraded = info
                    groups[scope, stem, packet][row["role"]] = (family, verdict)
                    for c in counters:
                        c[verdict] += 1
                        if downgraded:
                            c["pass_parsed_as_uncertain"] += 1
            for c in counters:
                c["calls"] += 1
                c["usable"] += int(usable)
                c["known_tokens"] += sum(x for x in tokens if type(x) is int)
                c["missing_usage"] += int(any(type(x) is not int for x in tokens))
            if usable and row["finished"] is not None:
                latencies[mid].append(row["finished"] - row["started"])
        for (scope, _, _), members in groups.items():
            if members.keys() != READERS or len({f for f, _ in members.values()}) != 2:
                pairs[scope]["unpaired_packets"] += 1
                continue
            votes = [v for _, v in members.values()]
            flags = sum(v in ("gap", "invalid") for v in votes)
            pairs[scope]["matched"] += 1
            pairs[scope][
                ("both_pass" if votes == ["pass", "pass"] else "no_flag_uncertain")
                if not flags
                else ("one_flag" if flags == 1 else "both_flag")
            ] += 1
    for mid, times in latencies.items():
        models[mid]["median_usable_seconds"] = round(median(times), 1)
    for scope, by_model in reviewers.items():
        if scope in ("other", "diagnostic"):
            continue
        for c in (scopes[scope], *by_model.values()):
            c["objections"] = c["gap"] + c["invalid"]
            if c["usable"]:
                c["objection_fraction"] = round(c["objections"] / c["usable"], 4)
    return {
        "scope": "Live journal dispatch rows only. Gap/invalid flags are objections, not confirmed errors. Packet pairs require distinct families and the same job, version and input. Citations and repeated claims are self-reports or exact matches. No grades.",
        "total": counts,
        "models": models,
        "review_requests": scopes,
        "reviewers_by_scope": reviewers,
        "review_pairs": pairs,
        "handoffs": handoffs,
        "excluded": excluded,
    }
