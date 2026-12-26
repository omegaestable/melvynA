"""Explicit network verbs. Local reporting and demonstration never need a key."""

import argparse
import asyncio
import json
import math
import os
import shutil
import sys
from pathlib import Path

import httpx
from pydantic import ValidationError

from . import __version__
from .calibration import calibrate
from .credentials import ProblemError, location
from .demo import Scripted, demo_manifest
from .domain import Blocker
from .evaluation import (
    current_panel,
    extract,
    freeze,
    grade,
    make_plan,
    prompt_digest,
    rotations,
    source_files,
    validate_plan,
)
from .providers import ACTIVE as TEAM
from .providers import (
    COUNCIL,
    LEGACY_MUSE,
    MAX_OUTPUT,
    PROFESSOR_MAX,
    REFEREE,
    ROSTER,
    SOL,
    SOL_OUTPUT,
    Client,
)
from .report import export, local_usage, progress
from .scheduler import Scheduler, limits, snapshot
from .storage import HOME, Journal, digest, safe_input, save
from .tooling import arxiv_search, isolated, squares_examples
from .workflows import execute

TASKS = ("audit", "research", "literature", "notation", "explain", "compute", "formalize")


def file_text(path):
    if (
        path.is_symlink()
        or not path.is_file()
        or path.stat().st_size > 1_000_000
        or ".secrets" in (p.casefold() for p in path.resolve().parts)
        or path.name.casefold().startswith(".env")
    ):
        raise ProblemError("Expected a small, explicit non-secret text file")
    return safe_input(path.read_bytes().decode("utf-8"))


def parser():
    p = argparse.ArgumentParser(prog="melvyna", description=__doc__)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    from .autonomous import register

    register(sub)
    council = sub.add_parser("council", help="Plan 200 rotating assignments in ten panels")
    council.add_argument("--live", action="store_true")
    council.add_argument(
        "--students-200",
        action="store_true",
        help="200 students plus 10 postdocs and 20 reviews on --hyperfield or --erdos-200",
    )
    council.add_argument(
        "--from-professor", metavar="RUN", help="Use a verified Erdos 200 task list"
    )
    profile = council.add_mutually_exclusive_group()
    profile.add_argument(
        "--erdos-200",
        action="store_true",
        help="Investigate prime progressions in five matched pairs",
    )
    profile.add_argument(
        "--hyperfield", action="store_true", help="Use all five pairs on Batch 3 Problem 5"
    )
    platform = sub.add_parser(
        "platform", help="Verify project access and read Ultramath availability"
    )
    platform.add_argument("--team", default="Costa Rica")
    platform.add_argument("--project", default="melvynA")
    discovery = platform.add_mutually_exclusive_group()
    discovery.add_argument(
        "--usage", action="store_true", help="Show team-wide five-hour and weekly usage"
    )
    discovery.add_argument(
        "--capacity",
        action="store_true",
        help="Check VM and private project limits without waking or changing them",
    )
    numerical = sub.add_parser(
        "endpoint-scan", help="Exact Erdős 200 count and optional private CPU comparison"
    )
    numerical.add_argument("--live", action="store_true", help="One private standard Platform chat")
    doctor = sub.add_parser("doctor", help="Check local prerequisites without reading keys")
    doctor.add_argument("--offline", action="store_true")
    sub.add_parser("demo", help="Offline proof audit with two scripted controls")
    sub.add_parser(
        "history", help="Offline run failures, outcomes, assignments and native activity"
    )
    check_reviews = sub.add_parser(
        "recheck", help="Reparse a recorded Professor-first review pair offline"
    )
    check_reviews.add_argument("id")
    check_reviews.add_argument(
        "--export",
        action="store_true",
        help="Write a separate private inspection copy under .melvyn/rechecks",
    )
    check_reviews.add_argument(
        "--slot", default="opening", choices=("opening", "draft-0", "draft-1", "draft-2")
    )
    sub.add_parser(
        "usage", help="Read local live request counts, tokens and latency without a network call"
    )
    c = sub.add_parser("catalog", help="Discover the project catalog online")
    c.add_argument("--provider", choices=["openmathos"], default="openmathos")
    c = sub.add_parser("calibrate", help="Run one synthetic question per project model")
    c.add_argument("--live", action="store_true", required=True)
    for name in ("report", "resume", "status"):
        q = sub.add_parser(name)
        q.add_argument("id")
        if name == "resume":
            q.add_argument("--live", action="store_true")
            q.add_argument("--allow-openai", action="store_true")
    q = sub.add_parser("search", help="Query arXiv metadata without a model")
    q.add_argument("query")
    q.add_argument("--count", type=int, default=5)
    q.add_argument("--out", type=Path, default=HOME / "literature.json")
    q = sub.add_parser("check", help="Run a tool in a pinned, networkless container")
    q.add_argument("kind", choices=["python", "tex", "lean"])
    q.add_argument("file", type=Path)
    solve = sub.add_parser("solve", help="Solve one exact problem with blind verification")
    solve.add_argument("problem", type=Path)
    solve.add_argument("--author", choices=TEAM, default="deepseek")
    solve.add_argument("--effort", default="high")
    solve.add_argument("--blocker", type=Path, help="Qualified hard obstruction for Kimi")
    solve.add_argument(
        "--from-ultramath",
        metavar="TRIAL",
        help="Test one finished same-question DeepSeek swarm lead with --team",
    )
    solve.add_argument(
        "--team",
        action="store_true",
        help="Add six mathematical specialists and one checked editorial pass",
    )
    solve.add_argument(
        "--live", action="store_true", help="Dispatch the previewed research workflow"
    )
    ultra = sub.add_parser("ultramath", help="Preview one private native research swarm")
    ultra.add_argument("problem", type=Path)
    ultra.add_argument("--members", type=int, default=8)
    ultra.add_argument("--minutes", type=int, default=10)
    ultra.add_argument(
        "--startup-seconds",
        type=int,
        default=0,
        help="Extra observation time for a reported swarm start, up to 600 seconds",
    )
    ultra.add_argument(
        "--live", action="store_true", help="Create a private project and request a swarm"
    )
    q = sub.add_parser("run")
    q.add_argument("task", choices=TASKS)
    question = q.add_mutually_exclusive_group(required=True)
    question.add_argument("--problem", type=Path)
    question.add_argument(
        "--from-council",
        metavar="RUN",
        help="Continue a single-question council with same-family Kimi findings",
    )
    question.add_argument(
        "--from-workshop",
        nargs=2,
        metavar=("RUN", "PANEL"),
        help="Reaudit a frozen First Proof panel or continue research with its two student notes and --blocker",
    )
    q.add_argument(
        "--sol-price-ceiling",
        nargs=2,
        type=float,
        metavar=("INPUT", "OUTPUT"),
        help="Enable Sol exchange at conservative USD rates per million tokens",
    )
    q.add_argument("--proof", type=Path)
    q.add_argument("--source", type=Path, action="append", default=[])
    q.add_argument(
        "--hypothesis",
        action="append",
        default=[],
        help="Available hypothesis for exact literature checks",
    )
    q.add_argument("--header", type=Path)
    q.add_argument("--author", choices=TEAM)
    q.add_argument(
        "--referee",
        action="append",
        choices=(*TEAM, REFEREE),
        default=[],
        help="Request an eligible blind reviewer for research or audit (two required overall)",
    )
    q.add_argument(
        "--arxiv-query",
        help="Public search terms only. Freeze arXiv leads for research or literature.",
    )
    q.add_argument(
        "--quick", action="store_true", help="One focused research draft and two blind reviews"
    )
    q.add_argument("--worker", choices=TEAM, help="Select a specialist for a routine task")
    q.add_argument(
        "--checker", choices=TEAM, help="Hold a separate checker fixed in routine comparisons"
    )
    q.add_argument(
        "--author-family",
        action="append",
        default=[],
        choices=sorted({m.split("/")[0] for m in ROSTER.values()}),
    )
    q.add_argument(
        "--effort", help="Override reasoning level only if every assigned worker supports it"
    )
    q.add_argument("--profile", choices=["project", "three-family"], default="project")
    q.add_argument("--live", action="store_true", required=True)
    q.add_argument("--blocker", type=Path, help="An independently diagnosed hard research blocker")
    q.add_argument(
        "--professor-feedback-only",
        action="store_true",
        help="One authorized consultation for diagnosis and assignments only. Leave the solution to workers.",
    )
    q.add_argument("--allow-openai", action="store_true")
    q.add_argument(
        "--continue-diagnosis",
        metavar="BLOCKED_RUN",
        help="Recover the verified Kimi receipt from a comparison interrupted by the original lock.",
    )
    q.add_argument(
        "--feedback-comparison",
        metavar="PRIOR_RUN",
        help="Authorize one separate hints-only arm after a research consultation on this question.",
    )
    q.add_argument(
        "--professor-output",
        type=int,
        help="Professor output including reasoning, default and maximum 128000 tokens",
    )
    q.add_argument(
        "--professor-waves",
        type=int,
        default=1,
        help="Authorize 1 to 4 Professor rounds. Lower initial ceilings double up to 128000.",
    )
    q.add_argument(
        "--http-retry-budget",
        type=int,
        default=0,
        help="Bounded extra attempts for explicit HTTP 502/503/504 worker responses",
    )
    q.add_argument("--usd", type=float, default=0)
    q.add_argument(
        "--price-ceiling",
        nargs=2,
        type=float,
        metavar=("INPUT", "OUTPUT"),
        help="USD per million tokens, conservative upper bounds",
    )
    subbench = sub.add_parser("bench").add_subparsers(dest="action", required=True)
    match = subbench.add_parser(
        "match", help="Prepare or score a private matched comparison offline"
    )
    source = match.add_mutually_exclusive_group(required=True)
    source.add_argument("--manifest", type=Path, help="Frozen ProverBench screen")
    source.add_argument("--batch3", action="store_true", help="Corrected First Proof Batch 3")
    match.add_argument("--run", help="Ladder journal or Professor-first parent campaign")
    match.add_argument("--native", nargs="+", default=[], metavar="TRIAL")
    match.add_argument("--members", type=int, default=8)
    match.add_argument("--minutes", type=int, default=10)
    match.add_argument("--startup-seconds", type=int, default=0)
    match.add_argument("--grades", nargs=2, type=Path, metavar=("FIRST", "SECOND"))
    ladder = subbench.add_parser("ladder", help="Freeze matched ProverBench standard/team solves")
    ladder.add_argument(
        "--fetch", action="store_true", help="Verify and project pinned source on first use"
    )
    ladder.add_argument("--level", choices=("ugd", "qe"), default="qe")
    ladder.add_argument("--split", choices=("screen", "holdout"), default="screen")
    ladder.add_argument("--count", type=int, choices=range(1, 9), default=2)
    ladder.add_argument("--seed", type=int, default=42)
    ladder.add_argument("--effort", choices=("low", "high"), default="high")
    ladder.add_argument("--out", type=Path, default=HOME / "ladder.json")
    rotate = subbench.add_parser("rotations", help="Print balanced specialist assignments offline")
    rotate.add_argument("--seed", type=int, default=20261221)
    rotate.add_argument("--checker", choices=TEAM, required=True)
    rotate.add_argument("--three-family", action="store_true")
    subbench.add_parser("fetch", help="Download only pinned statement sources and baseline prompt")
    plan = subbench.add_parser("plan")
    plan.add_argument(
        "--suite",
        choices=["firstproof-pilot", "firstproof-quotient", "firstproof-workshop"],
        default="firstproof-pilot",
    )
    plan.add_argument("--seed", type=int, default=20261221)
    plan.add_argument(
        "--councils",
        choices=["F", "R", "both"],
        help="Restrict the quotient diagnostic to complete councils",
    )
    plan.add_argument(
        "--effort",
        default="low",
        help="Common effort (low by default, or provider for provider defaults)",
    )
    plan.add_argument(
        "--parallel",
        type=int,
        choices=range(1, 9),
        default=4,
        help="Concurrent requests across independent arms",
    )
    plan.add_argument(
        "--quick", action="store_true", help="Three requests per selected quotient council"
    )
    plan.add_argument(
        "--compact", action="store_true", help="One draft per council, no repair, 24 calls maximum"
    )
    plan.add_argument(
        "--three-family", action="store_true", help="Compatibility alias for the current roster"
    )
    plan.add_argument("--out", type=Path, default=HOME / "plan.json")
    run = subbench.add_parser("run")
    run.add_argument("--manifest", type=Path, required=True)
    run.add_argument("--live", action="store_true", required=True)
    score = subbench.add_parser("score")
    score.add_argument("id")
    score.add_argument("--grades", type=Path, required=True)
    return p


def workshop_handoff(run_id, panel, *, audit=False):
    """Recover a frozen candidate for review or two student notes for research."""
    parent = Journal(run_id)
    try:
        parent.verify()
        m = parent.manifest
        job = next((j for j in m["jobs"] if j["id"] == panel), None)
        if (
            m.get("suite") != "firstproof-workshop"
            or not job
            or digest(job["problem"]) != job["sha256"]
            or not parent.result("result/" + panel)
        ):
            raise ProblemError("Expected a completed First Proof workshop panel")
        author = next((k for k in TEAM if ROSTER[k] == job["seats"]["author"]), None)
        if not author:
            raise ProblemError("Unrecognized workshop author")
        if audit:
            candidate = parent.result("candidate/" + panel + "/1")
            if not candidate or candidate["sha256"] != digest(candidate["text"]):
                raise ProblemError("Missing or changed workshop candidate")
            return (
                job["problem"],
                author,
                {
                    "run": run_id,
                    "panel": panel,
                    "candidate": candidate,
                },
            )
        notes = {}
        for role in ("build", "test"):
            slot = f"{panel}/{role}"
            row = parent.call(slot)
            if (
                not row
                or row["status"] != "ok"
                or row["model"] != ROSTER[author]
                or row["role"] != role
            ):
                raise ProblemError(
                    "Workshop needs two complete student notes. Use --problem for fresh attempts."
                )
            receipt = parent.get(row["receipt"])
            if receipt["actual"] != row["model"] or not receipt["text"].strip():
                raise ProblemError("Unverified workshop contribution")
            notes[role] = {"text": receipt["text"], "receipt": row["receipt"]}
        return job["problem"], author, {"run": run_id, "panel": panel, "notes": notes}
    finally:
        parent.close()


def council_handoff(run_id, author):
    """Freeze only verified mathematical replies. Never import reviews or private logs."""
    from .council import assignments

    parent = Journal(run_id)
    try:
        parent.verify()
        m = parent.manifest
        if (
            m["kind"] != COUNCIL
            or m["mode"] != "live"
            or len({j["problem"] for j in m["jobs"]}) != 1
        ):
            raise ProblemError("Expected a single-question council")
        original = m["jobs"][0]["problem"]
        notes = {}
        for name, seats in assignments(m).items():
            if seats["author"] != ROSTER[author]:
                continue
            slot = name + "/postdoc"
            row = parent.call(slot)
            if not row or row["status"] != "ok":
                continue
            receipt = parent.get(row["receipt"])
            packet = json.loads(parent.get(row["request"])["messages"][-1]["content"])
            if not (
                row["role"] == "postdoc"
                and row["model"] == receipt["actual"] == ROSTER["kimi"]
                and packet.get("original") == original
                and receipt["text"].strip()
            ):
                raise ProblemError("Unverified council contribution")
            notes[slot] = {"text": receipt["text"], "receipt": row["receipt"]}
        if not notes:
            raise ProblemError("No completed Kimi reports for this author family")
        source = {"run": run_id, "notes": notes}
        if brief := m.get("professor_brief"):
            source["task_list"] = {
                k: brief[k] for k in ("summary", "feedback", "tasks") if k in brief
            }
        return original, source
    finally:
        parent.close()


def research_manifest(args, models):
    if not 0 <= args.http_retry_budget <= 10:
        raise ProblemError("HTTP retry budget must be between 0 and 10")
    if not 1 <= args.professor_waves <= 4:
        raise ProblemError("Professor waves must be between 1 and 4")
    team = {name: ROSTER[name] for name in TEAM if ROSTER[name] in models}
    if args.quick and (args.task != "research" or args.allow_openai or args.blocker):
        raise ProblemError("Quick mode is for worker-only research")
    parent = None
    council = None
    if args.from_council:
        if args.task != "research" or not args.blocker:
            raise ProblemError("Council continuation requires research with a blocker")
        author = args.author or "inkling"
        original, council = council_handoff(args.from_council, author)
    elif args.from_workshop:
        if args.task == "audit" and (args.proof or args.source):
            raise ProblemError("Workshop audit uses the frozen question and candidate alone")
        if args.task != "audit" and not (args.task == "research" and args.blocker):
            raise ProblemError(
                "Use audit or research with a curated --blocker for a workshop panel"
            )
        original, author, parent = workshop_handoff(*args.from_workshop, audit=args.task == "audit")
        if args.author and args.author != author:
            raise ProblemError("Keep the original author family to preserve blind review")
    else:
        original = file_text(args.problem)
        author = args.author or "inkling"
    seats = current_panel(author)
    contributors = list(args.author_family)
    if parent and args.task == "audit":
        contributors.extend(ROSTER[k].split("/")[0] for k in (author, "kimi"))
    if args.task in ("research", "audit"):
        excluded = set(contributors)
        if args.task == "research":
            excluded.add(seats["author"].split("/")[0])
        else:
            seats = {}
        eligible = [
            name
            for name in (*TEAM, REFEREE)
            if ROSTER[name].split("/")[0] not in excluded and ROSTER[name] in models
        ]
        if len(set(args.referee)) != len(args.referee) or len(args.referee) > 2:
            raise ProblemError("Choose at most two distinct referees")
        if not set(args.referee) <= set(eligible) or len(eligible) < 2:
            raise ProblemError(
                "Reviewer contributed or is unavailable. Need two independent families."
            )
        chosen = list(dict.fromkeys([*args.referee, *eligible]))[:2]
        # Keep the dedicated referee in the adversarial seat even when requested first.
        chosen.sort(key=lambda name: name == REFEREE)
        seats.update(referee_a=ROSTER[chosen[0]], referee_b=ROSTER[chosen[1]])
    elif args.referee:
        raise ProblemError("Referee selection applies only to research and audit")
    if args.arxiv_query is not None and (
        args.task not in ("research", "literature")
        or args.quick
        or not 1 <= len(args.arxiv_query.strip()) <= 300
    ):
        raise ProblemError(
            "Use a nonempty public query (up to 300 characters) with full research or literature"
        )
    if args.task in ("compute", "notation", "literature", "formalize", "explain"):
        specialist = (
            args.worker
            or {
                "compute": "inkling",
                "notation": "inkling",
                "literature": "inkling",
                "formalize": "deepseek",
                "explain": "inkling",
            }[args.task]
        )
        checker = args.checker or ("inkling" if specialist == "deepseek" else "deepseek")
        if specialist == checker or specialist not in team or checker not in team:
            raise ProblemError("Choose two distinct eligible specialist and checker families")
        seats = {"author": team[specialist], "referee_a": team[checker]}
    elif args.worker or args.checker:
        raise ProblemError("Specialist overrides are available only on routine tasks")
    if not original.strip():
        raise ProblemError("Empty problem")
    sources = []
    for i, path in enumerate(args.source):
        content = file_text(path)
        sources.append({"id": f"source-{i + 1}", "content": content, "sha256": digest(content)})
    job = {
        "id": args.task,
        "arm": "direct",
        "case": digest(original)[:12],
        "problem": original,
        "sha256": digest(original),
        "sources": sources,
        "seats": seats,
        "author_families": contributors,
    }
    if args.hypothesis:
        if args.task not in ("research", "literature") or args.quick:
            raise ProblemError("--hypothesis applies to full research or literature checks only")
        job["hypotheses"] = args.hypothesis
    if args.task == "audit":
        if parent:
            candidate = parent.pop("candidate")
            job.update(proof=candidate["text"], intent=candidate["intent"])
        elif not args.proof:
            raise ProblemError("Audit requires --proof")
        else:
            job["proof"] = file_text(args.proof)
        if not job["proof"].strip():
            raise ProblemError("Empty proof")
    elif args.proof:
        raise ProblemError("Use --source for supporting material")
    if args.header:
        if args.task != "formalize":
            raise ProblemError("A fixed Lean header applies to formalization only")
        job["header"] = file_text(args.header)
    assigned = (
        set(seats.values())
        if args.task == "research"
        else {seats["referee_a"], seats["referee_b" if args.task == "audit" else "author"]}
    )
    if not assigned <= models.keys():
        raise ProblemError("Required worker missing from catalog")
    effort = args.effort
    if effort is None and all("low" in models[mid].supported_reasoning_efforts for mid in assigned):
        effort = "low"
    if effort == "provider":
        effort = None
    for mid in assigned:
        models[mid].options(effort)
    effort_choice = "provider-default" if args.effort == "provider" or effort is None else effort
    m = {
        "kind": args.task,
        "mode": "live",
        "roles": prompt_digest(args.task, args.quick),
        "jobs": [job],
        "catalog": snapshot(models),
        "effort": effort,
        "effort_choice": effort_choice,
        "limits": limits(9) if args.task == "research" else limits(2),
        "allow_openai": False,
    }
    if args.task == "formalize" and args.header:
        m["limits"]["calls"] = 3
    if council:
        m["council_parent"] = council
    if parent:
        m["workshop_parent"] = parent
        if args.task == "audit":
            m.update(quick=True, roles=prompt_digest("audit", quick=True))
            m["limits"]["output"] = MAX_OUTPUT
        elif args.price_ceiling:
            # Reuse two notes. Without a consultation give two students Kimi's new tasks.
            m["limits"]["calls"] -= 2
    if args.quick:
        m.update(quick=True, limits=limits(3, 1200, MAX_OUTPUT, 300))
    if args.arxiv_query is not None:
        job["arxiv_query"] = safe_input(args.arxiv_query.strip())
    if args.task == "research" and not args.quick and (sources or args.arxiv_query):
        seats["literature"] = seats["author"]
        m["limits"]["calls"] += 1
    if args.blocker:
        from .domain import hard_obstruction

        blocker = Blocker.model_validate_json(file_text(args.blocker))
        if args.task != "research" or not hard_obstruction(blocker):
            raise ProblemError(
                "Postdoc requires two failed approaches to a hard mathematical obstruction"
            )
        if ROSTER["kimi"] not in models:
            raise ProblemError("Kimi Pro missing from catalog")
        models[ROSTER["kimi"]].options(effort)
        m.update(blocker=blocker.model_dump(), postdoc=ROSTER["kimi"])
        m["limits"]["calls"] += 1
    m["limits"]["http_retry_budget"] = args.http_retry_budget
    m["limits"]["calls"] += args.http_retry_budget
    if args.professor_feedback_only and args.professor_waves != 1:
        raise ProblemError("Feedback-only research permits a single consultation")
    if args.continue_diagnosis is not None:
        if not args.feedback_comparison:
            raise ProblemError("Diagnosis recovery requires a feedback comparison")
        m["continue_diagnosis"] = args.continue_diagnosis
    if args.feedback_comparison is not None:
        if not args.professor_feedback_only or not args.allow_openai:
            raise ProblemError("A comparison requires explicit OpenAI permission and feedback only")
        m["feedback_comparison"] = args.feedback_comparison
    if (
        args.allow_openai
        or args.sol_price_ceiling
        or args.professor_feedback_only
        or args.price_ceiling
        or args.usd
        or args.professor_output is not None
        or args.professor_waves > 1
    ):
        if not (
            args.task == "research"
            and args.allow_openai
            and args.blocker
            and (args.price_ceiling or args.sol_price_ceiling)
            and math.isfinite(args.usd)
            and args.usd > 0
            and all(
                math.isfinite(r) and r > 0
                for r in [*(args.price_ceiling or []), *(args.sol_price_ceiling or [])]
            )
        ):
            raise ProblemError(
                "Mixed research requires explicit permission, blocker, positive cap and rates"
            )
        if not args.price_ceiling and (
            args.professor_feedback_only
            or args.professor_output is not None
            or args.professor_waves > 1
        ):
            raise ProblemError("Professor options require --price-ceiling")
        if args.sol_price_ceiling and args.professor_feedback_only:
            raise ProblemError("Keep the Sol exchange separate from feedback-only comparisons")
        waves = args.professor_waves if args.price_ceiling else 0
        m.update(
            allow_openai=True,
            professor_mode="feedback"
            if args.professor_feedback_only
            else "research"
            if waves
            else "disabled",
            professor_waves=waves,
        )
        m["limits"].update(
            calls=m["limits"]["calls"] + 4 * waves,
            usd=args.usd,
            seconds=5400 + 3600 * waves,
        )
        total_reserve = 0
        if args.sol_price_ceiling:
            sol_in, sol_out = args.sol_price_ceiling
            cost = (m["limits"]["input"] * sol_in + SOL_OUTPUT * sol_out) / 1_000_000
            m["sol"] = {
                "model": SOL,
                "effort": "xhigh",
                "rates": args.sol_price_ceiling,
                "calls": 2 + waves,
                "reserve": cost,
            }
            total_reserve += cost * (2 + waves)
            m["limits"]["calls"] += 3 + waves
            m["limits"]["seconds"] += 5400
        if not waves:
            if total_reserve > args.usd:
                raise ProblemError("Sol reservations exceed the authorized cap")
            return safe_input(m)
        m["price_ceiling"] = dict(zip(("input", "output"), args.price_ceiling))
        # An explicit ceiling must fit the authorized cap. Never silently shrink it.
        rate_in, rate_out = args.price_ceiling
        output_cap = args.professor_output
        if output_cap is None:
            output_cap = PROFESSOR_MAX
        if not 1 <= output_cap <= PROFESSOR_MAX:
            raise ProblemError("Invalid Professor token ceiling")
        m["limits"]["professor_output"] = output_cap
        professor_caps = [
            min(PROFESSOR_MAX, output_cap * (2**wave)) for wave in range(args.professor_waves)
        ]
        total_reserve += (
            sum(m["limits"]["input"] * rate_in + cap * rate_out for cap in professor_caps)
            / 1_000_000
        )
        if total_reserve > args.usd:
            raise ProblemError(
                f"OpenAI reservations ${total_reserve:.2f} exceed the authorized cap"
            )
        m["professor_output_caps"] = professor_caps
        from .domain import qualify

        qualify(blocker, m, m["limits"]["calls"], m["limits"]["seconds"])
    if args.task == "research" and not args.quick and not (parent or council or args.blocker):
        from .solution import configure

        configure(m)
        m["review_format"] = 2
    return safe_input(m)


def score(args):
    log = Journal(args.id)
    try:
        if log.manifest["kind"] != "pilot":
            raise ProblemError("Expected a pilot run")
        export(log)
        root = log.path / "report"
        entries = json.loads(file_text(args.grades))
        if not isinstance(entries, list) or not all(isinstance(r, dict) for r in entries):
            raise ProblemError("Use the anonymous grading template")
        scores = {r["id"]: r["scores"] for r in entries}
        summary = json.loads((root / "summary.json").read_bytes())
        jobs = summary["jobs"].values()
        ids = {j["anonymous_id"] for j in jobs if j["status"] not in ("blocked", "blank")}
        if (
            len(entries) != len(scores)
            or ids != set(scores)
            or any(j["status"] == "pending" for j in jobs)
        ):
            raise ProblemError("Grades must match the completed blind bundle")
        if log.manifest.get("suite") == "proverbench" and any(
            not isinstance(v, list) or len(v) == 1 for v in scores.values()
        ):
            raise ProblemError("Supply two independent human grades per paper or an empty list")
        out = grade([{**j, "scores": scores.get(j["anonymous_id"], [])} for j in jobs])
        save(root / "human-grades.json", entries)
        export(log)
        print(json.dumps(out, indent=2))
    finally:
        log.close()


async def run_log(log, client):
    print("Run", log.id, flush=True)
    try:
        if log.manifest["mode"] == "scripted":
            log.checkpoint("computation/grid", squares_examples())
        if log.manifest["kind"] == COUNCIL:
            from .council import run

            await run(Scheduler(log, client))
        else:
            await execute(Scheduler(log, client))
    finally:
        try:
            print(export(log))
        finally:
            log.close()


async def dispatch(a):
    if a.command == "endpoint-scan":
        from .endpoint_scan import evidence, probe

        print(json.dumps(evidence()))
        if a.live:
            print(json.dumps(await probe()))
        return
    if a.command == "recheck":
        from contextlib import closing

        from .campaign import recheck

        with closing(Journal(a.id)) as log:
            print(json.dumps(recheck(log, a.slot, export=a.export), indent=2))
        return
    if a.command == "ultramath":
        from .native import question_packet, startup_allowance, swarm_request, wave
        from .platform import status

        packet = question_packet(file_text(a.problem))
        request = swarm_request(packet, a.members, a.minutes)
        startup = startup_allowance(a.startup_seconds)
        catalog = await status()
        if (
            catalog["ultramath_swarm"]["deepseek"] != "offered"
            or (catalog["max_subagents"] or 0) < a.members
        ):
            raise ProblemError("DeepSeek native route or requested member count unavailable")
        print(
            "One private project. Platform quota separate. Requested members",
            a.members,
            "minutes",
            a.minutes,
            "maximum observation seconds",
            a.minutes * 60 + 180 + startup,
            "packet",
            digest(request),
            flush=True,
        )
        if a.live:
            print(
                await wave([packet], members=a.members, minutes=a.minutes, startup_seconds=startup)
            )
        return
    if a.command == "history":
        from .history import history

        print(json.dumps(history(), indent=2))
        return
    if a.command == "reconcile":
        from .reconciliation import reconcile

        return reconcile(a)
    if a.command in ("health", "frontier", "theory", "professor-status"):
        from .director import inspect_campaign

        print(json.dumps(inspect_campaign(a.id, a.command), indent=2, ensure_ascii=False))
        return
    if a.command == "autonomous":
        from .autonomous import launch

        return await launch(a)
    if hasattr(a, "out") and (
        a.out.exists()
        or a.out.is_symlink()
        or any(
            p.casefold() == ".secrets" or p.casefold().startswith(".env")
            for p in a.out.resolve().parts
        )
    ):
        raise ProblemError("Use a fresh, non-secret output path")
    if a.command == "usage":
        print(json.dumps(local_usage(), indent=2))
        return
    if a.command == "platform":
        from .platform import status

        print(
            json.dumps(
                await status(
                    team_name=a.team, project_name=a.project, usage=a.usage, capacity=a.capacity
                ),
                indent=2,
            )
        )
        return
    if a.command == "doctor":
        print(
            json.dumps(
                {
                    "python": sys.version.split()[0],
                    "offline": True,
                    "credentials": {
                        p: location(p, Path(".")) for p in ("openmathos", "openai", "platform")
                    },
                    "executables": {
                        k: bool(shutil.which(k)) for k in ("docker", "lean", "lake", "pdflatex")
                    },
                    "images": {
                        k: bool(os.environ.get("MELVYNA_" + k + "_IMAGE"))
                        for k in ("PYTHON", "LEAN", "TEX")
                    },
                },
                indent=2,
            )
        )
        return
    if a.command == "demo":
        return await run_log(Journal.create(demo_manifest()), Scripted())
    if a.command in ("report", "status"):
        log = Journal(a.id)
        try:
            print(progress(log) if a.command == "status" else export(log))
        finally:
            log.close()
        return
    if a.command == "check":
        result = isolated(a.kind, file_text(a.file))
        print(json.dumps(result, indent=2))
        if result["status"] != "ok":
            raise SystemExit(2)
        return
    if a.command == "search":
        save(a.out, {"query": a.query, "leads": arxiv_search(a.query, a.count)})
        print(a.out)
        return
    if a.command == "bench" and a.action == "match":
        from .matching import compare

        wrapper = json.loads(file_text(a.manifest)) if a.manifest else None
        grades = [json.loads(file_text(p)) for p in a.grades or []]
        return compare(wrapper, a.run, a.native, a.members, a.minutes, grades, a.startup_seconds)
    if a.command == "bench" and a.action == "rotations":
        roster = list(TEAM)
        if a.checker not in roster:
            raise ProblemError("Selected checker is unavailable in this profile")
        schedule = rotations([k for k in roster if k != a.checker], a.seed)
        print(
            json.dumps({"seed": a.seed, "checker": a.checker, "rounds_by_case": schedule}, indent=2)
        )
        return
    if a.command == "bench" and a.action == "fetch":
        cases, _ = extract(source_files(download=True))
        print("Verified", len(cases), "statements including the corrected Batch 3 problem 10.")
        return
    if a.command == "bench" and a.action == "score":
        return score(a)
    if a.command == "resume":
        from .autonomous import ROOT, launch

        if (ROOT / a.id / "state.json").is_file():
            a.resume = a.id
            return await launch(a)
        log = Journal(a.id)
        if log.manifest.get("opening_protocol"):
            log.close()
            raise ProblemError("Use First Proof campaign resume, never a child journal")
        if log.manifest["mode"] == "scripted":
            return await run_log(log, Scripted())
        if log.manifest["kind"] in ("council100", "referee_screen") or any(
            LEGACY_MUSE in j.get("seats", {}).values() for j in log.manifest.get("jobs", [])
        ):
            log.close()
            raise ProblemError("Read-only run. Use report or create a new plan.")
        if not a.live or log.manifest["kind"] == "calibration":
            log.close()
            raise ProblemError("Live runs require --live. Calibration is single pass.")
        if any(ROSTER["kimi"] in j.get("seats", {}).values() for j in log.manifest.get("jobs", [])):
            log.close()
            raise ProblemError("Historical Kimi runs are read-only")
        if log.manifest.get("allow_openai") and not a.allow_openai:
            log.close()
            raise ProblemError("Resuming mixed research requires --allow-openai")
        async with Client(timeout=600 if log.manifest.get("solution") else 360) as c:
            if snapshot(await c.discover()) != log.manifest["catalog"]:
                log.close()
                raise ProblemError("Catalog changed. Cannot resume with different assignments.")
            if log.manifest.get("sol"):
                await c.discover_sol()
            return await run_log(log, c)
    wrapper = (
        json.loads(a.manifest.read_bytes()) if a.command == "bench" and a.action == "run" else None
    )
    long_workers = a.command == "solve" or (
        wrapper and wrapper["plan"].get("suite") == "proverbench"
    )
    async with Client(timeout=600 if long_workers else 360) as c:
        models = await c.discover()
        save(HOME / "catalog.json", snapshot(models))
        if a.command == "catalog":
            print(
                json.dumps(
                    {
                        "enabled": snapshot(models),
                        "inactive": [mid for name, mid in ROSTER.items() if mid not in models],
                        "project_roster": list(ROSTER),
                        "rotation": TEAM,
                        "independent_referee": ROSTER[REFEREE]
                        if ROSTER[REFEREE] in models
                        else None,
                        "hard_math_postdoc": ROSTER["kimi"] if ROSTER["kimi"] in models else None,
                    },
                    indent=2,
                )
            )
        elif a.command == "council":
            from .council import plan as council_plan
            from .council import professor_brief

            brief = None
            if a.from_professor:
                if not a.erdos_200:
                    raise ProblemError("--from-professor requires --erdos-200")
                parent = Journal(a.from_professor)
                try:
                    brief = professor_brief(parent)
                finally:
                    parent.close()

            m = council_plan(
                models,
                None if a.erdos_200 else source_files(),
                hyperfield=a.hyperfield,
                expanded=a.students_200,
                erdos=a.erdos_200,
                brief=brief,
            )
            print("Council", digest(m), m["pool"], "postdoc", m["postdoc"], m["limits"], flush=True)
            if a.live:
                await run_log(Journal.create(m), c)
        elif a.command == "calibrate":
            await calibrate(c, models)
        elif a.command == "solve":
            flags = [
                "run",
                "research",
                "--problem",
                str(a.problem),
                "--author",
                a.author,
                "--effort",
                a.effort,
                "--live",
            ]
            if a.blocker:
                flags.extend(["--blocker", str(a.blocker)])
            manifest = research_manifest(parser().parse_args(flags), models)
            from .solution import configure

            configure(manifest)
            manifest["review_format"] = 2
            manifest["explain"] = False
            manifest["limits"]["calls"] -= 1
            if a.team:
                from .team import expand

                expand(manifest)
            if a.from_ultramath:
                from .native import research_lead

                if not a.team:
                    raise ProblemError("--from-ultramath requires --team")
                job = manifest["jobs"][0]
                lead = research_lead(a.from_ultramath, job["problem"], job["seats"]["author"])
                manifest["native_lead"] = lead
                print("Unverified native lead", lead["trial"], lead["receipt"], flush=True)
            print(
                "Solve",
                manifest["jobs"][0]["sha256"],
                manifest["jobs"][0]["seats"],
                list(manifest.get("team", {})),
                "plan",
                digest(manifest),
                manifest["limits"],
                flush=True,
            )
            if a.live:
                await run_log(Journal.create(manifest), c)
        elif a.command == "run":
            manifest = research_manifest(a, models)
            if manifest.get("sol"):
                await c.discover_sol()
            await run_log(Journal.create(manifest), c)
        elif a.action == "ladder":
            from . import ladder

            plan = ladder.plan(
                models,
                ladder.statements(fetch=a.fetch),
                level=a.level,
                split=a.split,
                count=a.count,
                seed=a.seed,
                effort=a.effort,
            )
            freeze(plan, a.out)
            print(a.out, digest(plan), plan["selection"], plan["limits"])
            print("Matched cases", [job["case"] for job in plan["jobs"][::2]])
        elif a.action == "plan":
            plan = make_plan(
                models,
                source_files(),
                a.seed,
                not a.three_family,
                effort=None if a.effort == "provider" else a.effort,
                compact=a.compact,
                suite=a.suite,
                councils=a.councils,
                quick=a.quick,
                parallel=a.parallel,
            )
            freeze(plan, a.out)
            print(a.out, digest(plan), plan["comparison"], plan["limits"])
        elif a.action == "run":
            if wrapper["plan"].get("suite") == "proverbench":
                from . import ladder

                plan = ladder.validate(wrapper, models, ladder.statements())
            else:
                plan = validate_plan(a.manifest, models, source_files())
                if plan["version"] not in (6, 7, 8):
                    raise ProblemError("Historical benchmark roster. Create a new plan.")
            await run_log(Journal.create(plan), c)


def main():
    try:
        asyncio.run(dispatch(parser().parse_args()))
    except KeyboardInterrupt:
        print("Stopped by operator.", file=sys.stderr)
        raise SystemExit(130) from None
    except ProblemError as e:
        raise SystemExit(str(e)) from None
    except (OSError, ValueError, KeyError, TypeError, ValidationError, httpx.HTTPError) as e:
        raise SystemExit(
            f"Operation failed ({type(e).__name__}). Check inputs and provider availability."
        ) from None
