"""Seven-hour closed-book public replay. Three independent batch queues."""

import argparse
import asyncio
import json
import random
import re
import secrets
import sqlite3
import time
import uuid
from contextlib import closing
from pathlib import Path

import httpx

from . import council, swarm
from .credentials import ProblemError
from .evaluation import extract, grade, source_files
from .overlap import SharedLanes
from .providers import Client
from .report import export
from .scheduler import Scheduler
from .storage import HOME, Journal, digest, save, write

ROOT = HOME / "firstproof"
PIN = {
    "batch1": (
        "batch-1/11a4d2cbe41d9ca1a21ec7b99b025a529d206ea4/First_Proof.tex",
        "970602fcce08525d2b7580cfb0694252e2af26ba31b91c6aa3ae47e80de158a2",
    ),
    "batch2": (
        "batch-2/274625a22e4748d5f9264ba3614353461520bd20/batch-2-raw-outputs/Batch2Problems/problems.json",
        "fd35b53ab6c5ca0f40178bc929eff4939a3d03d77bee899315e9663078bf77b0",
    ),
}
CONTROL = "Closed book. Solve the exact question with a rigorous self-contained argument. Identify any unresolved step. At most 1200 words."


def inputs(fetch=False):
    data = source_files(download=fetch)
    raw = {}
    for name, (url, sha) in PIN.items():
        file = HOME / "sources" / name
        if fetch and not file.exists():
            r = httpx.get(
                "https://raw.githubusercontent.com/1stproof/" + url, timeout=30, trust_env=False
            )
            r.raise_for_status()
            if digest(r.content) != sha:
                raise ProblemError("Source drift: " + name)
            file.write_bytes(r.content)
        if not file.exists() or digest(file.read_bytes()) != sha:
            raise ProblemError("Missing or changed " + name + ". Use --fetch for missing inputs.")
        raw[name] = file.read_text(encoding="utf8")
    first = raw["batch1"]
    macros = "\n".join(
        line
        for line in first.split(r"\title")[0].splitlines()
        if line.startswith((r"\newcommand", r"\DeclareMath"))
    )
    body = (
        first.split(r"\section{The questions}", 1)[1]
        .split(r"\begin{enumerate}", 1)[1]
        .split(r"\end{enumerate}", 1)[0]
    )
    body = re.sub(
        r"\\begin\{itemize\}.*?\\end\{itemize\}",
        lambda m: m[0].replace(r"\item ", r"\subitem "),
        body,
        flags=re.DOTALL,
    )
    parts = re.split(r"(?m)^\\item\s+", body)[1:]
    cases = {
        f"B1-prob-{i:03}": macros + "\n" + q.strip().replace(r"\subitem ", r"\item ")
        for i, q in enumerate(parts, 1)
    }
    rows = json.loads(raw["batch2"])["problems"]
    cases.update({"B2-" + r["id"]: r["latex"] for r in rows})
    cases.update({k: v for k, v in extract(data)[0].items() if k.startswith("B3-")})
    keys = [f"B{b}-prob-{i:03}" for i in range(1, 11) for b in range(1, 4)]
    if (
        len(rows) != 10
        or set(cases) != set(keys)
        or len({v.strip() for v in cases.values() if v.strip()}) != 30
    ):
        raise ProblemError("Expected three complete distinct batches")
    return data, {k: cases[k] for k in keys}


def select_cases(cases, count, seed):
    if not 1 <= count <= len(cases):
        raise ProblemError(f"Sample size must be between 1 and {len(cases)}")
    return {key: cases[key] for key in random.Random(seed).sample(sorted(cases), count)}


def batch_three(cases):
    """All ten corrected questions in source order, independent of a random sample."""
    return {key: cases[key] for key in (f"B3-prob-{i:03}" for i in range(1, 11))}


def plan(models, data, key, question, index, *, legacy_joint=False):
    m = council.plan(models, data, hyperfield=True, expanded=True)
    swarm.configure(m, {"students": 40, "panels": 2, "parallel": 12}, index, {})
    shared = {
        "obligation": {
            "id": key,
            "acceptance": "Resolve the exact statement or isolate one proved partial result and the first missing implication.",
        }
    }
    for j, aim in zip(
        m["jobs"], ("Prove or construct", "Disprove or expose an obstruction to"), strict=True
    ):
        if legacy_joint:
            from .providers import ROSTER

            j["rotation"] = m["pool"].index(ROSTER["deepseek"])
        j.update(
            case=key,
            problem=question,
            sha256=digest(question),
            group="First Proof",
            focus=aim
            + " the requested conclusion. For a construction problem check every specification. A failed proof is not a counterexample.",
            research_memory=shared,
            isolated=True,
        )
    m.update(
        obligation=key,
        corpus_sha256=digest(shared),
        control=CONTROL,
        policy="Public replay. Two isolated direct controls and two opposing panels. No retrieval, paid calls or repairs.",
    )
    m["swarm"]["track"] = "firstproof"
    m["limits"].update(
        calls=48,
        seconds=2460,
        review_seconds=650,
        integration_seconds=480,
        author_seconds=330,
        export_seconds=30,
        output=24576,
        draft_review_output=24576,
    )
    return m


async def execute_case(log, client):
    scheduler = Scheduler(log, client)
    m = log.manifest

    async def baseline(i):
        try:
            await scheduler.ask(
                f"control/{i}", "baseline", m["pool"][i], m["control"], m["jobs"][0]["problem"]
            )
        except ProblemError as exc:
            log.checkpoint(f"blocked/{i}", str(exc))

    async with asyncio.TaskGroup() as group:
        group.create_task(council.run(scheduler))
        if not m.get("full_replay"):
            for i in range(2):
                group.create_task(baseline(i))
    log.verify()
    if not m.get("full_replay"):
        export(log)
    return scheduler.halt


def collect(log, path, key):
    rows = log.rows()
    results = {}
    joint = log.manifest.get("full_replay")
    for job in [] if joint else log.manifest["jobs"]:
        r = log.result("result/" + job["id"]) or {}
        results[job["id"]] = {
            "arm": job["team"],
            "intent": r.get("intent"),
            "status": r.get("status", "missing"),
            "reviews": [v["verdict"] for v in r.get("review", [])],
            "independent": r.get("independent_pair", False),
            "partial_pass": r.get("standalone_pass", False),
            "text": r.get("text", ""),
        }
    for i in range(0 if joint else 2):
        slot = f"control/{i}"
        row = log.call(slot) or {}
        results[slot] = {
            "arm": log.manifest["pool"][i],
            "status": row.get("status", "missing"),
            "text": log.get(row["receipt"])["text"] if row.get("status") == "ok" else "",
        }
    for slot, r in results.items():
        text = r.pop("text")
        if text:
            code = digest([log.id, slot])[:20]
            write(
                path / "blind" / (code + ".md"), log.manifest["jobs"][0]["problem"] + "\n\n" + text
            )
            r.update(
                code=code,
                sha256=digest(text),
                file_hash=digest((path / "blind" / (code + ".md")).read_bytes()),
            )
    usage = [(log.get(r["receipt"]).get("usage") or {}) if r["receipt"] else {} for r in rows]
    return {
        "case": key,
        "attempts": len(rows),
        "arms": results,
        "unknown_usage": sum(u.get("total_tokens") is None for u in usage),
        "known_tokens": sum(u.get("total_tokens") or 0 for u in usage),
    }


def solution_report(path, state):
    cases = state["cases"]
    candidates = []
    blanks = blocked = pending = 0
    for key, item in cases.items():
        arm = item.get("arms", {}).get("collaborative", {})
        if not item.get("done"):
            pending += 1
        elif arm.get("status") == "blank":
            blanks += 1
        elif arm.get("status") in ("candidate_proof", "candidate_disproof") and arm.get("code"):
            file = path / "blind" / (arm["code"] + ".md")
            if digest(file.read_bytes()) != arm["file_hash"]:
                raise ProblemError("Edited blind manuscript")
            candidates.append(f"- [{key}](blind/{file.name})")
        else:
            blocked += 1
    lines = [
        "# First Proof benchmark",
        "",
        f"**{len(candidates)} of {len(cases)}** questions have a full candidate with two independent passes.",
        f"{blanks} blanks · {blocked} blocked · {pending} unfinished",
        "",
        "Human grading determines correctness. Blank answers score zero.",
        "",
    ]
    if sample := state.get("sample"):
        lines += [f"Random seed `{sample['seed']}`.", ""]
    if cap := state.get("openai_cap_usd"):
        claimed = state.get("openai_claimed_usd", 0)
        if state.get("opening_protocol"):
            lines += [f"Planned OpenAI maximum USD {claimed:.5f} against a USD {cap:.2f} cap.", ""]
        else:
            lines += [f"OpenAI reservations total ${claimed:.3f} against a ${cap:.2f} cap.", ""]
    if state.get("opening_protocol"):
        lines += [
            "Planned maximum includes one conditional continuation. Actual costs unknown.",
            "Human acceptance unrecorded. Lean unchecked.",
            "",
        ]
        for key, item in cases.items():
            output = path / key / "evidence.md"
            status = item.get("arms", {}).get("collaborative", {}).get("status", "unfinished")
            link = f"[{key}]({key}/evidence.md)" if output.exists() else key
            stage = item.get("review_stage")
            finding = (
                f"reviewed {stage} | {item['candidate_digest']}"
                if stage
                else item.get("reason", "")
            )
            lines.append(f"- {link} | {status} | {finding} | journal {item.get('run', 'pending')}")
    lines += candidates
    write(path / "results.md", "\n".join(lines) + "\n")


async def drive(path, state, plans, client):
    client = SharedLanes(client)

    def persist():
        save(path / "state.json", state)
        save(
            path / "blind" / "grading-template.json",
            {
                r["code"]: []
                for c in state["cases"].values()
                for r in c.get("arms", {}).values()
                if "code" in r
            },
        )

    async def lane(keys):
        for key in keys:
            m = plans[key]
            item = state["cases"][key]
            if item.get("done"):
                continue
            if state.get("halt"):
                return
            left = state["deadline"] - time.time()
            if "run" not in item and left < 1690:
                state["halt"] = "Insufficient completion time"
                persist()
                return
            log = Journal(item["run"]) if "run" in item else Journal.create(m)
            with closing(log):
                item["run"] = log.id
                persist()
                if log.manifest != m:
                    raise ProblemError("Frozen child changed")
                log.deadline = min(log.deadline, state["deadline"])
                finish = log.deadline
                if m.get("full_replay"):
                    log.deadline = min(finish, log.deadline - m["limits"]["seconds"] + 1050)
                print(key, log.id, flush=True)
                if "mixed" in item:
                    item["mixed"]["skip"] = "Interrupted continuation quarantined. No replay."
                elif any(r["status"] in ("pending", "unknown") for r in log.rows()):
                    item["quarantine"] = "Uncertain dispatch, no replay"
                elif time.time() < log.deadline:
                    halt = await execute_case(log, client)
                    if halt:
                        state["halt"] = halt
                else:
                    item["expired"] = True
                if m.get("full_replay"):
                    from .full_replay import continuation

                    arm = None
                    if (
                        not state.get("halt")
                        and not any(k in item for k in ("mixed", "expired", "quarantine"))
                        and finish - time.time() > 780
                    ):
                        item["mixed"] = {"status": "pending"}
                        persist()
                        try:
                            arm = await continuation(
                                log, client, path / key, item["mixed"], finish, state, persist
                            )
                            item["mixed"]["status"] = "finished"
                        except (ProblemError, ValueError, KeyError, OSError) as exc:
                            item["mixed"]["status"] = type(exc).__name__
                        if item["mixed"].get("uncertain"):
                            state["halt"] = "Uncertain OpenAI usage requires reconciliation"
                item.update(collect(log, path, key))
                if m.get("full_replay"):
                    item["arms"]["collaborative"] = arm or {
                        "arm": "collaborative",
                        "status": "blocked",
                    }
                item["done"] = True
                persist()

    persist()
    if state.get("sample"):
        order = state["sample"]["cases"]
        queues = [order[i::3] for i in range(3)]
    else:
        queues = [[key for key in plans if key.startswith(b)] for b in ("B1", "B2", "B3")]
    async with asyncio.TaskGroup() as group:
        for keys in queues:
            group.create_task(lane(keys))
    if any(m.get("full_replay", {}).get("solution") for m in plans.values()):
        solution_report(path, state)
    print(state.get("halt", "Finished, awaiting human grading"), path)


def evaluate(path, state, scores):
    rows = []
    expected = set()
    for key, item in state["cases"].items():
        if not item.get("done"):
            raise ProblemError("Campaign unfinished")
        for arm in item["arms"].values():
            code = arm.get("code")
            if code:
                expected.add(code)
                if digest((path / "blind" / (code + ".md")).read_bytes()) != arm["file_hash"]:
                    raise ProblemError("Edited blind manuscript")
            marks = scores.get(code, [])
            if marks and (not isinstance(marks, list) or len(marks) < 2):
                raise ProblemError("Supply two independent grades or leave the array empty")
            rows.append(
                {
                    **arm,
                    "case": key,
                    "scores": marks,
                    "status": arm["status"] if code or arm["status"] == "blank" else "blocked",
                }
            )
    if set(scores) != expected:
        raise ProblemError("Grade IDs differ from frozen outputs")
    return grade(rows)


async def main(args):
    batch3 = getattr(args, "batch3", False)
    if batch3 and (
        args.resume or args.sample_size is not None or args.seed is not None or not args.full
    ):
        raise ProblemError("--batch3 selects a new full campaign without a random draw")
    if args.grades and (not args.resume or args.live):
        raise ProblemError("Grade offline with --resume ID --grades FILE")
    if args.resume and not re.fullmatch("[0-9a-f]{16}", args.resume):
        raise ProblemError("Invalid campaign ID")
    if args.resume and (
        args.sample_size is not None or args.seed is not None or getattr(args, "team", False)
    ):
        raise ProblemError("Resume uses the original sample and seed")
    if getattr(args, "team", False) and not args.full:
        raise ProblemError("--team requires a new full campaign")
    if args.seed is not None and args.sample_size is None:
        raise ProblemError("--seed requires --sample-size")
    path = ROOT / (args.resume or uuid.uuid4().hex[:16])
    if args.resume and not args.live:
        state = json.loads((path / "state.json").read_text(encoding="utf8"))
        if args.grades:
            print(
                json.dumps(
                    evaluate(path, state, json.loads(args.grades.read_text(encoding="utf-8-sig"))),
                    indent=2,
                )
            )
            return
        items = list(state["cases"].values())
        mixed = [i["mixed"] for i in items if "mixed" in i]
        if mixed or state.get("opening_protocol"):
            arms = [
                i["arms"]["collaborative"] for i in items if "collaborative" in i.get("arms", {})
            ]
            print(
                "Double-pass candidates awaiting human grading",
                sum(
                    a["status"] in ("candidate_proof", "candidate_disproof") and bool(a.get("code"))
                    for a in arms
                ),
                "blanks",
                sum(a["status"] == "blank" for a in arms),
                "blocked",
                sum(a["status"] == "blocked" for a in arms),
            )
            if mixed:
                print(
                    "Sol",
                    sum(i.get("sol", 0) for i in mixed),
                    "Professor",
                    sum(i.get("professor", 0) for i in mixed),
                    "OpenAI reserved USD",
                    round(sum(i.get("reserved", 0) for i in mixed), 3),
                    "native answers",
                    sum(i.get("native") == "coordinator_answer" for i in mixed),
                )
        if state.get("openai_cap_usd"):
            print(
                "OpenAI claimed USD",
                state.get("openai_claimed_usd", 0),
                "of",
                state["openai_cap_usd"],
                "(includes in-flight reservations)",
            )
        print(
            "Attempts",
            sum(i.get("attempts", 0) for i in items + mixed),
            "known tokens",
            sum(i.get("known_tokens", 0) for i in items + mixed),
            "unknown usage",
            sum(i.get("unknown_usage", 0) for i in items + mixed),
            "seconds left",
            max(0, int(state["deadline"] - time.time())),
        )
        print(
            sum(bool(v.get("done")) for v in state["cases"].values()),
            f"/{len(items)} processed",
            state.get("halt", ""),
            path,
        )
        return
    data, cases = inputs(args.fetch)
    sample = None
    if args.resume:
        initial = json.loads((path / "state.json").read_text(encoding="utf8"))
        sample = initial.get("sample")
        if sample:
            cases = (
                batch_three(cases)
                if sample.get("batch") == 3
                else select_cases(cases, len(sample["cases"]), sample["seed"])
            )
            if list(cases) != sample["cases"] or set(cases) != set(initial["cases"]):
                raise ProblemError("Frozen sample changed")
    elif batch3:
        cases = batch_three(cases)
        sample = {"batch": 3, "seed": 0, "cases": list(cases)}
    elif args.sample_size is not None:
        seed = args.seed if args.seed is not None else secrets.randbits(64)
        cases = select_cases(cases, args.sample_size, seed)
        sample = {"seed": seed, "cases": list(cases)}
    if sample:
        print("Sample seed", sample["seed"], "cases", ", ".join(cases), flush=True)
    count = len(cases)
    async with Client(timeout=900 if args.full else 360) as client:
        models = await client.discover()
        modern = args.full and (not args.resume or initial.get("opening_protocol") == 1)
        if args.resume and bool(initial.get("openai_cap_usd")) != args.full:
            raise ProblemError("Resume requires the original protocol")
        if modern:
            from . import campaign
            from .providers import PROFESSOR, SOL

            windows = await client.discover_paid([SOL, PROFESSOR])
            routing = sample["seed"] if sample else 0
            saved = (
                next(iter(json.loads((path / "plans.json").read_bytes()).values()))
                if args.resume
                else {}
            )
            plans = campaign.freeze(
                models,
                windows,
                cases,
                routing,
                args.usd,
                args.project_calls,
                args.confirm_prices,
                team=saved.get("expanded_team", getattr(args, "team", False)),
                enhanced=not args.resume or saved.get("evidence_protocol") == 2,
                opening_timeout=saved.get("opening_seconds", 1500),
                agent_timeout=saved.get("request_seconds", 900),
                case_seconds=saved.get("limits", {}).get(
                    "seconds", min(5400, 25200 // ((count + 2) // 3) - 30)
                ),
            )
            first = next(iter(plans.values()))
            print(
                "OpenAI USD",
                first["reservations"],
                "project calls",
                first["worker_ceiling"],
                "routing seed",
                routing,
                "seconds per case",
                first["limits"]["seconds"],
            )
            if args.live and not args.allow_openai:
                raise ProblemError("Explicit OpenAI authorization required")
        else:
            plans = {
                k: plan(models, data, k, q, i, legacy_joint=True)
                if args.full
                else plan(models, data, k, q, i)
                for i, (k, q) in enumerate(cases.items())
            }
        if args.full and not modern:
            from .full_replay import RESERVE, enable
            from .platform import status
            from .providers import PROFESSOR, SOL

            maximum = round(count * RESERVE, 3)
            if (args.live or args.allow_openai or args.usd) and (
                not args.allow_openai or not 0 < args.usd <= maximum or args.usd == float("inf")
            ):
                raise ProblemError(
                    f"Full replay requires --allow-openai and a finite --usd cap in (0, {maximum}]"
                )
            windows = await client.discover_paid([SOL, PROFESSOR])
            if (await status())["ultramath_swarm"]["deepseek"] != "offered":
                raise ProblemError("DeepSeek Ultramath unavailable")
            cap = args.usd or maximum
            for m in plans.values():
                enable(m, windows, cap)
            print(
                f"Full replay: up to {count} private Platform trials, {3 * count} Sol calls and "
                f"{count} qualified Professor calls. Campaign OpenAI ceiling USD",
                cap,
            )
        elif not args.full and (args.allow_openai or args.usd):
            raise ProblemError("Paid replay requires --full")
        fingerprint = digest([sample, plans]) if sample else digest(plans)
        print(
            f"{count} problems, up to {count} double-reviewed candidates, 7-hour ceiling"
            if modern
            else f"{count} problems, {2 * count} collaborating teams, up to {count} double-reviewed candidates, 7-hour ceiling"
            if args.full
            else f"{count} problems, {2 * count} controls, {2 * count} panels, "
            f"{48 * count} requests, 7-hour ceiling",
            fingerprint,
        )
        if not args.live:
            return
        if not args.resume:
            path.mkdir(parents=True)
        print("Campaign", path.name, flush=True)
        with closing(sqlite3.connect(path / "lock.db", timeout=0)) as lock:
            lock.execute("BEGIN EXCLUSIVE")
            if args.resume:
                state = json.loads((path / "state.json").read_text(encoding="utf8"))
                if state["digest"] != fingerprint:
                    raise ProblemError("Catalog or plans changed")
                if state.get("halt") in ("quota", "authentication", "permission", "credential"):
                    state.pop("halt")
            else:
                save(path / "plans.json", plans)
                state = {
                    "digest": fingerprint,
                    "deadline": time.time() + 25200,
                    "cases": {k: {} for k in cases},
                    "openai_cap_usd": args.usd,
                    "openai_claimed_usd": 0,
                }
                if sample:
                    state["sample"] = sample
            if modern:
                if not args.resume:
                    state.update(
                        opening_protocol=1,
                        plan_digest=digest(plans),
                        openai_claimed_usd=first["reservations"]["total"],
                    )
                elif digest(json.loads((path / "plans.json").read_text(encoding="utf8"))) != digest(
                    plans
                ):
                    raise ProblemError("Stored plan changed")
                await campaign.drive(path, state, plans, client, report=solution_report)
            else:
                await drive(path, state, plans, client)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--resume")
    parser.add_argument(
        "--batch3", action="store_true", help="All ten corrected Batch 3 questions in order"
    )
    parser.add_argument(
        "--sample-size", type=int, help="Sample without replacement from all 30 questions"
    )
    parser.add_argument(
        "--seed", type=int, help="Reproduce a sample. Defaults to a fresh random seed."
    )
    parser.add_argument("--grades", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--full",
        action="store_true",
        default=True,
        help="Professor-first, then same-family campaign if needed (default)",
    )
    mode.add_argument(
        "--direct", dest="full", action="store_false", help="Historical isolated comparison only"
    )
    parser.add_argument("--allow-openai", action="store_true")
    parser.add_argument(
        "--team",
        action="store_true",
        help="Add a synthesizer per case and two tests plus Kimi for the sole follow-up",
    )
    parser.add_argument(
        "--usd",
        type=float,
        default=0,
        help="Total OpenAI ceiling including openings and one continuation",
    )
    parser.add_argument(
        "--project-calls", type=int, help="Confirmed separate Open Math OS request allowance"
    )
    parser.add_argument(
        "--confirm-prices",
        type=float,
        nargs=4,
        metavar=("ASTRA_IN", "ASTRA_OUT", "SOL_IN", "SOL_OUT"),
        help="Confirm checked USD per million ceilings (16 60 4 15)",
    )
    args = parser.parse_args()
    if args.live and args.full and (not args.allow_openai or args.usd <= 0):
        parser.error(
            "Full research requires --allow-openai and a positive --usd cap. Use --direct only for the isolated comparison."
        )
    asyncio.run(main(args))
