"""Explicit network verbs. Local reporting and demonstration never need a key."""

import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

import httpx
from pydantic import ValidationError

from .calibration import calibrate
from .credentials import ProblemError, location
from .demo import Scripted, demo_manifest
from .evaluation import (
    extract,
    freeze,
    grade,
    make_plan,
    rotations,
    source_files,
    validate_plan,
)
from .execution import run_log
from .planning import TASKS, council_handoff, file_text, parser, research_manifest, workshop_handoff
from .providers import ACTIVE as TEAM
from .providers import (
    LEGACY_MUSE,
    REFEREE,
    ROSTER,
    Client,
)
from .report import export, local_usage, progress
from .scheduler import snapshot
from .storage import HOME, Journal, digest, save
from .tooling import arxiv_search, isolated

__all__ = [
    "TASKS",
    "council_handoff",
    "dispatch",
    "file_text",
    "main",
    "parser",
    "research_manifest",
    "run_log",
    "score",
    "workshop_handoff",
]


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


async def dispatch(a):
    if a.command == "erdos-five":
        from .five import launch

        return await launch(a)
    if a.command == "ask":
        from .standalone import launch

        return await launch(a)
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
        from .impact import impact

        print(json.dumps(history() if a.impact is None else impact(a.impact), indent=2))
        return
    if a.command == "reconcile":
        from .reconciliation import reconcile

        return reconcile(a)
    if a.command == "campaign-index":
        from .campaign_index import rebuild

        print(rebuild(a.id))
        return
    if a.command in ("health", "frontier", "theory", "professor-status"):
        from .director import inspect_campaign

        # Windows pipes may use a legacy code page. Escape mathematical symbols
        # in machine-readable JSON while keeping UTF-8 terminals legible.
        escape = not sys.stdout.isatty() or (sys.stdout.encoding or "").lower() != "utf-8"
        print(json.dumps(inspect_campaign(a.id, a.command), indent=2, ensure_ascii=escape))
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
            flags = ["autonomous", "--resume", a.id]
            if a.live:
                flags.append("--live")
            if a.allow_openai:
                flags.append("--allow-openai")
            return await launch(parser().parse_args(flags))
        log = Journal(a.id)
        if log.manifest["kind"] == "erdos-five":
            log.close()
            raise ProblemError(f"Use melvyna erdos-five --resume {a.id} --live")
        if log.manifest["kind"] == "standalone":
            log.close()
            raise ProblemError("A single prompt cannot resume. Use report to read its receipt.")
        if log.manifest.get("expert_protocol"):
            log.close()
            raise ProblemError(
                "Resume the parent Erdős campaign, never an expert or council journal"
            )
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
        async with Client(
            timeout=log.limits.get("postdoc_seconds", 600 if log.manifest.get("solution") else 360)
        ) as c:
            if snapshot(await c.discover()) != log.manifest["catalog"]:
                log.close()
                raise ProblemError("Catalog changed. Cannot resume with different assignments.")
            if log.manifest.get("direct_blocker") and log.manifest.get("allow_openai"):
                if (
                    await c.discover_paid(log.manifest["paid_windows"])
                    != log.manifest["paid_windows"]
                ):
                    log.close()
                    raise ProblemError("Paid catalog changed since planning")
            elif log.manifest.get("sol"):
                await c.discover_sol()
            return await run_log(log, c)
    wrapper = (
        json.loads(a.manifest.read_bytes()) if a.command == "bench" and a.action == "run" else None
    )
    long_workers = a.command == "solve" or (
        wrapper and wrapper["plan"].get("suite") == "proverbench"
    )
    timeout = 1800 if a.command == "solve" and a.blocker else 600 if long_workers else 360
    async with Client(timeout=timeout) as c:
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
            from .planning import solve_manifest

            manifest = solve_manifest(a, models)
            if manifest["allow_openai"]:
                from .providers import PROFESSOR, SOL

                paid = [PROFESSOR, SOL] if manifest.get("sol") else [PROFESSOR]
                manifest["paid_windows"] = await c.discover_paid(paid)
                print("Conditional on fresh Kimi blocker", paid, manifest["paid_windows"])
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
                version=11 if a.compact else 10,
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
