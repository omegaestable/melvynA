"""Explicit network verbs. Local reporting and demonstration never need a key."""

import argparse
import json
import math
from pathlib import Path

from . import __version__
from .credentials import ProblemError
from .domain import Blocker
from .evaluation import (
    current_panel,
    prompt_digest,
)
from .providers import ACTIVE as TEAM
from .providers import (
    COUNCIL,
    MAX_OUTPUT,
    PROFESSOR_MAX,
    REFEREE,
    ROSTER,
    SOL,
    SOL_OUTPUT,
)
from .scheduler import limits, snapshot
from .storage import HOME, Journal, digest, safe_input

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
    ).add_argument(
        "--impact",
        nargs="*",
        metavar="RUN",
        help="Offline review, handoff and model counts on all or selected live journals",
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
        "--allow-openai", action="store_true", help="Allow one Kimi-gated Astra consultation"
    )
    solve.add_argument("--usd", type=float, default=0)
    solve.add_argument("--price-ceiling", nargs=2, type=float, metavar=("INPUT", "OUTPUT"))
    solve.add_argument(
        "--sol-price-ceiling",
        nargs=2,
        type=float,
        metavar=("INPUT", "OUTPUT"),
        help="Allow one Sol response after the two tests of Astra's proposal",
    )
    solve.add_argument(
        "--from-ultramath",
        metavar="TRIAL",
        help="Test one finished same-question DeepSeek swarm lead with --team",
    )
    solve.add_argument(
        "--team",
        action="store_true",
        help="Add a proof of the missing link and an independent counterexample test",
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
    ladder = subbench.add_parser("ladder", help="Freeze matched ProverBench solo/team solves")
    ladder.add_argument(
        "--fetch", action="store_true", help="Verify and project pinned source on first use"
    )
    ladder.add_argument("--level", choices=("ugd", "qe"), default="qe")
    ladder.add_argument("--split", choices=("screen", "holdout"), default="screen")
    ladder.add_argument("--count", type=int, choices=range(1, 9), default=2)
    ladder.add_argument("--seed", type=int, default=42)
    ladder.add_argument("--effort", choices=("low", "high"), default="high")
    profile = ladder.add_mutually_exclusive_group()
    profile.add_argument(
        "--compact",
        action="store_true",
        default=True,
        help="One solo draft and a focused team with the same blind gate (default)",
    )
    profile.add_argument(
        "--expanded",
        dest="compact",
        action="store_false",
        help="Rebuild the older version 10 standard versus expanded comparison",
    )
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


def solve_manifest(a, models):
    """Share research validation, including the aggregate reserve at the final input cap."""
    from .solution import focus

    args = parser().parse_args(["run", "research", "--problem", str(a.problem), "--live"])
    for name in (
        "author",
        "effort",
        "blocker",
        "allow_openai",
        "usd",
        "price_ceiling",
        "sol_price_ceiling",
    ):
        setattr(args, name, getattr(a, name))
    if args.allow_openai and not args.price_ceiling:
        raise ProblemError("A consultation requires --price-ceiling INPUT OUTPUT")
    m = research_manifest(args, models, single=True)
    focus(m)
    m["explain"] = False
    m["limits"]["calls"] -= 1
    if a.team:
        from .team import expand

        expand(m, compact=True)
    return m


def research_manifest(args, models, *, single=False):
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
        if single:
            from .solution import configure

            configure(m)
            models[ROSTER["kimi"]].options("high")
            m.update(direct_blocker=1, postdoc_effort="high")
            m["limits"]["postdoc_seconds"] = 1800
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
            calls=m["limits"]["calls"] + (3 if single else 4) * waves,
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
                "calls": 1 if single else 2 + waves,
                "reserve": cost,
            }
            total_reserve += cost * m["sol"]["calls"]
            if single:
                m["sol"]["after_consultation"] = True
                m["limits"]["calls"] += 1
            else:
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


def register(sub):
    from .reconciliation import register as billing_commands
    from .standalone import register as standalone_command

    billing_commands(sub)
    standalone_command(sub)
    five = sub.add_parser("erdos-five", help="Erdős 200, five blind priorities and Sol synthesis")
    five.add_argument("--resume", metavar="PARENT", help="Continue the original USD 200 allocation")
    mode = five.add_mutually_exclusive_group()
    mode.add_argument("--discover", action="store_true", help="Check both paid IDs only")
    mode.add_argument("--live", action="store_true", help="Authorize this continuous USD 200 run")
    for name in ("campaign-index", "health", "frontier", "theory", "professor-status"):
        sub.add_parser(name).add_argument("id")
    p = sub.add_parser("autonomous", help="Run linked Erdős 200 councils without Codex")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--erdos-200", action="store_true")
    mode.add_argument("--resume", metavar="CAMPAIGN")
    duration = p.add_mutually_exclusive_group()
    duration.add_argument("--hours", type=float, default=12)
    duration.add_argument("--until-stopped", action="store_true", help="No local campaign deadline")
    requests = p.add_mutually_exclusive_group()
    requests.add_argument(
        "--request-seconds", type=int, help="Timeout per request for --until-stopped"
    )
    requests.add_argument(
        "--no-request-timeout",
        action="store_true",
        help="Wait for dispatched calls on continuous campaigns, including on resume",
    )
    p.add_argument("--rounds", type=int, default=3, help="Maximum councils (default 3)")
    p.add_argument("--proof-pair", metavar="SHA256", help="One frozen proof pair, no exchanges")
    p.add_argument("--students-200", action="store_true")
    p.add_argument(
        "--continuous",
        action="store_true",
        help="Interleave panel pairs and exchanges until deadline",
    )
    p.add_argument(
        "--students",
        type=int,
        help="Explicit wide rotation (20–200 per panel). Omit for focused pairs.",
    )
    p.add_argument("--postdocs", type=int, help="Even number of panels per rotation")
    p.add_argument(
        "--expert-led",
        action="store_true",
        help="Two Kimi attempts, targeted tests and a fresh Kimi gate before Astra. "
        "Requires a funded focused continuous campaign.",
    )
    p.add_argument(
        "--ultramath-synthesis",
        action="store_true",
        help="One private Platform synthesis and independent direct check",
    )
    p.add_argument("--parallel", type=int, help="Maximum simultaneous council requests")
    p.add_argument("--blocker", type=Path)
    p.add_argument("--allow-openai", action="store_true")
    p.add_argument(
        "--professor-first",
        action="store_true",
        help="Open a new continuous campaign with one standard Astra attempt",
    )
    p.add_argument("--usd", type=float, default=0)
    p.add_argument("--professor-usd", type=float)
    p.add_argument("--sol-usd", type=float)
    p.add_argument(
        "--sol-supervision",
        action="store_true",
        help="Two independent mathematical attempts and one advisory synthesis per three focused councils, using surplus Sol funds",
    )
    p.add_argument("--sol-price-ceiling", nargs=2, type=float)
    p.add_argument("--price-ceiling", nargs=2, type=float)
    p.add_argument("--professor-waves", type=int, default=1)
    p.add_argument("--live", action="store_true")
