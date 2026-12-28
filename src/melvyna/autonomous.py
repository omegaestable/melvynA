"""Local, bounded research campaigns. The director never calls a model itself."""

import asyncio
import json
import math
import re
import sqlite3
import time
import uuid
from collections import Counter
from contextlib import closing

from . import council, funding
from .credentials import ProblemError
from .providers import Client
from .research_memory import FRONTIERS, collect, packet
from .storage import HOME, Journal, digest, save, write

ROOT = HOME / "campaigns"


def options(a):
    from .domain import Blocker, hard_obstruction
    from .planning import file_text

    if not math.isfinite(a.hours) or not 0 < a.hours <= 720 or not 1 <= a.rounds <= 100:
        raise ProblemError("Choose up to 720 hours and 1–100 councils")
    if not a.continuous and (
        a.ultramath_synthesis or any(x is not None for x in (a.students, a.postdocs, a.parallel))
    ):
        raise ProblemError("Custom rotations require --continuous")
    if a.continuous and a.students_200:
        raise ProblemError("Use --students with --continuous")
    if a.until_stopped and not a.continuous:
        raise ProblemError("--until-stopped requires --continuous")
    if a.no_request_timeout and not a.continuous:
        raise ProblemError("--no-request-timeout requires --continuous")
    if a.request_seconds is not None and (
        not a.until_stopped or not 60 <= a.request_seconds <= 14400
    ):
        raise ProblemError("Use --request-seconds 60–14400 with --until-stopped")
    panels = 20 if a.postdocs is None else a.postdocs
    focused = a.continuous and a.students is None
    if a.expert_led and not (focused and a.allow_openai and a.price_ceiling and a.blocker):
        raise ProblemError("Expert-led work requires a funded focused continuous Astra campaign")
    if a.sol_supervision and not (focused and a.allow_openai and a.sol_price_ceiling):
        raise ProblemError("Sol supervision requires a funded focused continuous campaign")
    students = (
        (2 if a.expert_led else 8) * panels
        if focused
        else (500 if a.students is None else a.students)
    )
    parallel = 24 if a.parallel is None else a.parallel
    if not (
        2 <= panels <= 100
        and panels % 2 == 0
        and (focused or 20 * panels <= students <= min(3000, 200 * panels))
        and students % 2 == 0
        and 1 <= parallel <= 64
    ):
        raise ProblemError(
            "Use even students and panels, 2–100 panels, 20–200 students per panel, up to 3000 students and parallel 1–64"
        )
    flags = []
    if a.allow_openai or a.usd or a.price_ceiling or a.sol_price_ceiling or a.professor_waves != 1:
        if not (
            a.allow_openai
            and a.blocker
            and math.isfinite(a.usd)
            and a.usd > 0
            and (a.price_ceiling or a.sol_price_ceiling)
        ):
            raise ProblemError("Paid exchange requires --blocker, --allow-openai, --usd and rates")
        flags = ["--allow-openai", "--usd", str(a.usd), "--professor-waves", str(a.professor_waves)]
        for key, rates in (
            ("--price-ceiling", a.price_ceiling),
            ("--sol-price-ceiling", a.sol_price_ceiling),
        ):
            if rates:
                if not all(math.isfinite(x) and x > 0 for x in rates):
                    raise ProblemError("Expected positive finite rates")
                flags.extend([key, *map(str, rates)])
    gap = file_text(a.blocker) if a.blocker else None
    if gap and not hard_obstruction(Blocker.model_validate_json(gap)):
        raise ProblemError("Expected a qualifying mathematical blocker")
    if a.blocker and not gap:
        raise ProblemError("Empty blocker")
    if not a.continuous and (
        a.sol_usd is not None or a.professor_usd is not None or a.professor_waves > 4
    ):
        raise ProblemError("Campaign allocations and more than four waves require --continuous")
    opening = 0
    if a.professor_first:
        from .campaign import OPENING_COST, RATES

        if not a.continuous or not a.allow_openai:
            raise ProblemError("--professor-first requires --continuous and --allow-openai")
        if tuple((a.price_ceiling or []) + (a.sol_price_ceiling or [])) != RATES:
            raise ProblemError("Confirm the standard Astra and Sol ceilings: 16 60 and 4 15")
        opening = OPENING_COST
    if a.proof_pair and (
        not focused
        or panels != 2
        or a.until_stopped
        or flags
        or gap
        or a.ultramath_synthesis
        or a.hours > 2
        or parallel > 4
    ):
        raise ProblemError(
            "Use --continuous --postdocs 2 --parallel 4 --hours 2 without additional providers"
        )
    return {
        **({"proof_pair": a.proof_pair} if a.proof_pair else {}),
        **({"task_routing": 1} if a.continuous and not a.proof_pair else {}),
        **(
            {"math_protocol": 2, "expert_protocol": 2 if a.expert_led else 1}
            if focused and not a.proof_pair
            else {}
        ),
        **({"sol_supervision": True} if a.sol_supervision else {}),
        **({"closure_first": 1} if a.expert_led else {}),
        "institution": a.continuous,
        "informed": a.continuous,
        "focused": focused,
        "ultramath_synthesis": a.ultramath_synthesis,
        "diagnostics": a.students is not None,
        "funding": funding.allocation(a, opening=opening) if a.continuous else {},
        "rounds": a.rounds,
        "usd": a.usd,
        "hours": a.hours,
        "until_stopped": a.until_stopped,
        "request_seconds": a.request_seconds,
        "wait_for_completion": a.continuous and a.request_seconds is None,
        "opening_usd": opening,
        "expanded": a.students_200,
        "flags": flags,
        "gap": gap,
        "continuous": a.continuous,
        "students": students,
        "panels": panels,
        "parallel": parallel,
    }


def deadline(state):
    return math.inf if state["deadline"] is None else state["deadline"]


def persist(path, state):
    save(path / "state.json", state)
    lines = [
        "# Erdős 200",
        council.ERDOS_200,
        "Status — " + state["status"],
        "Model findings remain unverified. Dollar figures are reservations.",
    ]
    if state["config"].get("institution"):
        from .campaign_index import headline

        lines[2:2] = headline(state)
        if candidate := state.get("candidate"):
            page = (
                "opening/evidence.md" if candidate["job"] == "opening" else candidate["job"] + ".md"
            )
            link = f"../../runs/{candidate['run']}/report/{page}"
            lines.append(f"[Full candidate for independent verification]({link})")
        else:
            lines.append("No full solution has passed both independent reviews.")
        lines.append("## Internal research record")
    for item in state["runs"]:
        rid = item["id"]
        page = "opening/evidence.md" if item["stage"] == "opening" else "index.md"
        lines.append(f"## [{rid}](../../runs/{rid}/report/{page})")
        lines.append(item["stage"] + " — " + item.get("summary", "in progress"))
        if item.get("skip"):
            lines.append("Skipped or interrupted · " + item["skip"])
        if item.get("exchange"):
            lines.append("Nominated for exchange · " + item["exchange"])
        lines.extend(item.get("findings", []))
    if "archive" in state or "bibliography" in state:
        lines.append("[Frozen cross-session mathematical memory](research-memory.json)")
    if state["config"].get("institution"):
        lines.extend(
            [
                "[Mathematics and outstanding assignments](mathematics.md)",
                "[Campaign dashboard](progress.json)",
                "[Research frontier](frontier.json)",
            ]
        )
    write(path / "report.md", "\n\n".join(lines) + "\n")


def remember(log, state, item):
    rows = log.rows()
    results = [log.result("result/" + j["id"]) or {} for j in log.manifest["jobs"]]
    counts = Counter(r.get("status", "missing") for r in results)
    reserved = sum(row["reserve"] or 0 for row in rows)
    item["reserved"] = reserved
    item["professor_calls"] = sum(row["role"] == "professor" for row in rows)
    item["summary"] = f"{dict(counts)}, {len(rows)} requests, ${reserved:.4f} reserved"
    item["done"] = True
    item["findings"] = []
    if any(
        r.get("closed") or r.get("status") in ("candidate_proof", "candidate_disproof")
        for r in results
    ):
        return "Candidate ready for human verification"
    if any(r["reserve"] and r["status"] in ("pending", "unknown", "failed") for r in rows):
        return "Check provider receipts before further paid work"
    if not any(r["status"] == "ok" for r in rows):
        return "No usable responses"
    seats = council.assignments(log.manifest) if item["stage"] == "council" else {}
    fresh = False
    for job, result in zip(log.manifest["jobs"], results):
        name = job["id"]
        author = seats.get(name, job.get("seats", {}))["author"]
        # The exchange draft incorporates later Sol and Professor work.
        row = log.call(name + "/postdoc") if seats or not result.get("text") else None
        text = (
            log.get(row["receipt"])["text"]
            if row and row["status"] == "ok"
            else result.get("text", "")
        ).strip()
        if not text:
            continue
        key = digest([author, " ".join(text.split())])
        if key in state["seen"]:
            continue
        fresh = True
        state["seen"].append(key)
        excerpt = text if len(text) <= 700 else text[:300] + " […] " + text[-390:]
        note = f"{log.id}/{name} — {excerpt}"
        item["findings"].append(note)
        state["memory"].setdefault(author, []).append(note)
    if not fresh and seats and not state["config"].get("continuous"):
        return "No distinct findings"
    if seats and state["config"].get("continuous"):
        state["stale"] = 0 if fresh else state.get("stale", 0) + 1
        if state["stale"] >= 5:
            return "No distinct findings across five focuses"


def rotation(m, cfg, index):
    """One pair per journal gives Kimi and Sol a chance to redirect the next pair."""
    offset = 2 * (index % (len(m["jobs"]) // 2))
    m["jobs"] = m["jobs"][offset : offset + 2]
    count = cfg["students"] // cfg["panels"]
    lenses = [
        "Derive a sharp quantitative inequality with explicit losses.",
        "Construct a hostile example that saturates the proposed bound.",
        "Seek a reduction using the common endpoint of all progressions.",
        "Separate average estimates from the worst exceptional case.",
        "Find a new intermediate lemma and a falsifiable test for it.",
    ]
    extra = {
        f"specialist_{i + 1}": lenses[i % 5] + " " + council.SPECIALISTS[council.WAVES[i // 5][0]]
        for i in range(count - 20)
    }
    roles = [role for wave in council.WAVES for role in wave] + list(extra)
    width = min(12, max(2, cfg["parallel"] // 2))
    m.update(
        students=2 * count,
        additional_roles=extra,
        campaign_waves=[roles[i : i + width] for i in range(0, len(roles), width)],
        policy="One matched pair per cycle. Family-specific findings inform subsequent work.",
    )
    m["limits"].update(calls=2 * (count + 3), parallel=cfg["parallel"])
    for model in m["pool"][:2]:
        m["model_parallel"][model] = width
    for job in m["jobs"]:
        job["focus"] += " " + lenses[(index // 5) % len(lenses)]


def next_council(models, state):
    cfg = state["config"]
    continuous = cfg.get("continuous")
    m = council.plan(models, erdos=True, expanded=cfg["expanded"] or continuous)
    if cfg.get("institution"):
        from .swarm import configure

        configure(m, cfg, sum(r["stage"] == "council" for r in state["runs"]), state)
        m["adaptive_context"] = True
        m.pop("arxiv_query", None)
        return m
    if continuous:
        rotation(m, cfg, sum(r["stage"] == "council" for r in state["runs"]))
    seats = council.assignments(m)
    for job in m["jobs"]:
        job.update(packet(state.get("archive"), seats[job["id"]]["author"]))
        if "research_memory" in job:
            for old, new in zip(council.ERDOS_FOCUSES, FRONTIERS, strict=True):
                if job["focus"].startswith(old):
                    job["focus"] = new + job["focus"][len(old) :]
                    break
    if state["runs"]:
        m.pop("arxiv_query", None)
        for job in m["jobs"]:
            author = seats[job["id"]]["author"]
            notes = state["memory"].get(author, [])
            if notes:
                job["focus"] += (
                    " Prior unverified work follows. Identify a missing implication, propose "
                    "a different route, and test it against a counterexample. Do not repeat "
                    "earlier claims. End with the exact remaining obstacle.\n"
                    + "\n".join(notes[-3:])
                )
        m["policy"] += " Follow-up openings use family-specific prior work and are not matched."
    return m


def exchange(models, path, config, parent=None):
    from .planning import parser, research_manifest

    source = (
        ["--from-council", parent, "--author", config.get("author", "inkling")]
        if parent
        else ["--problem", str(path / "problem.md")]
    )
    args = parser().parse_args(
        [
            "run",
            "research",
            *source,
            "--live",
            "--blocker",
            str(path / "gap.json"),
            *config["flags"],
        ]
    )
    return research_manifest(args, models)


def remaining_plan(cfg, runs):
    """The original consultation owns all Professor waves. Later cycles can use Sol."""
    flags = cfg["flags"]
    if not flags or not cfg.get("continuous"):
        return cfg
    remaining = round(cfg["usd"] - math.fsum(r["reserved"] for r in runs), 9)
    if not any(r["stage"] == "exchange" for r in runs):
        return cfg
    if "--price-ceiling" in flags and not any(r.get("professor_calls", 0) for r in runs):
        # Kimi may have resolved the previous obstruction without escalation.
        # Keep the original exact-question gate and reduce waves to fit unused funds.
        from .providers import PROFESSOR_MAX, SOL_OUTPUT
        from .scheduler import limits

        def charge(key, output):
            if key not in flags:
                return 0
            i = flags.index(key)
            return (limits(1)["input"] * float(flags[i + 1]) + output * float(flags[i + 2])) / 1e6

        professor = charge("--price-ceiling", PROFESSOR_MAX)
        sol = charge("--sol-price-ceiling", SOL_OUTPUT)
        wave_index = flags.index("--professor-waves") + 1
        for waves in range(int(flags[wave_index]), 0, -1):
            if waves * professor + (2 + waves) * sol <= remaining:
                revised = flags.copy()
                revised[wave_index] = str(waves)
                revised[flags.index("--usd") + 1] = str(remaining)
                return {**cfg, "flags": revised}
    if "--sol-price-ceiling" not in flags:
        return None
    i = flags.index("--sol-price-ceiling")
    from .providers import SOL_OUTPUT
    from .scheduler import limits

    cost = (limits(1)["input"] * float(flags[i + 1]) + SOL_OUTPUT * float(flags[i + 2])) / 1e6
    if remaining < 2 * cost:
        return None
    return {**cfg, "flags": ["--allow-openai", "--usd", str(remaining), *flags[i : i + 3]]}


async def drive(path, state, client, models):
    from .execution import run_log
    from .scheduler import snapshot

    cfg = state["config"]
    if cfg.get("institution"):
        from .director import direct

        return await direct(path, state, client, models)
    runs = state["runs"]
    if cfg["gap"]:
        write(path / "problem.md", council.ERDOS_200)
        write(path / "gap.json", cfg["gap"])
        check = exchange(models, path, cfg)
        if check.get("sol"):
            await client.discover_sol()
    while state["status"] == "running":
        left = int(state["deadline"] - time.time())
        pending = runs and not runs[-1].get("done")
        if left <= 0:
            state["status"] = "Deadline reached"
            break
        if pending:
            item = runs[-1]
            log = Journal(item["id"])
            if (
                log.manifest["catalog"] != snapshot(models)
                or digest(log.manifest) != item["digest"]
            ):
                log.close()
                raise ProblemError("Catalog or frozen plan changed")
        else:
            continuous = cfg.get("continuous")
            mixed = bool(
                cfg["gap"]
                and runs
                and runs[-1]["stage"] == "council"
                and (continuous or len(runs) == 1)
            )
            budget = remaining_plan(cfg, runs) if mixed else None
            mixed = budget is not None
            if (
                not mixed
                and not continuous
                and sum(r["stage"] == "council" for r in runs) >= cfg["rounds"]
            ):
                state["status"] = "Council limit reached"
                break
            m = (
                exchange(models, path, budget, runs[-1]["id"])
                if mixed
                else next_council(models, state)
            )
            if mixed:
                job = m["jobs"][0]
                job.update(packet(state.get("archive"), job["seats"]["author"]))
            limits = m["limits"]
            if left <= limits["review_seconds"]:
                state["status"] = "Insufficient time before review reserve"
                break
            limits["seconds"] = min(left, limits["seconds"])
            log = Journal.create(m)
            item = {"id": log.id, "stage": "exchange" if mixed else "council", "digest": digest(m)}
            runs.append(item)
            persist(path, state)
        log.deadline = min(log.deadline, state["deadline"])
        await run_log(log, client)
        with closing(Journal(item["id"])) as finished:
            finished.verify()
            state["status"] = remember(finished, state, item) or "running"
        persist(path, state)
    persist(path, state)
    print(state["status"], path / "report.md")


async def launch(a):
    if a.resume:
        if a.proof_pair:
            raise ProblemError("Resume uses the frozen proof packet")
        if (
            a.professor_first
            or a.expert_led
            or a.until_stopped
            or a.request_seconds is not None
            or a.sol_supervision
        ):
            raise ProblemError("Resume uses the original opening and deadline settings")
        if not re.fullmatch("[a-f0-9]{16}", a.resume):
            raise ProblemError("Invalid campaign ID")
        path = ROOT / a.resume
        if not (path / "state.json").is_file():
            raise ProblemError("Unknown campaign")
    else:
        cfg = options(a)
        if cfg.get("proof_pair"):
            from .proof_pair import load_pair

            archive = load_pair(cfg["proof_pair"])
            print(
                "One signed exclusion pair, maximum 27 project calls, no exchanges.",
                digest(archive),
            )
        elif cfg["informed"]:
            from .erdos_brief import bibliography

            archive = bibliography(
                council.literature_search(council.ERDOS_QUERY, newest=True) if a.live else None,
                focused=cfg.get("math_protocol") == 2,
            )
            print(
                "Research memory:",
                digest(archive)[:12],
                "curated literature, exact scan and local theory graph",
            )
            if a.expert_led:
                print(
                    "Expert-led pair with 2 independent Kimi attempts, 2 targeted tests, 1 joint draft. "
                    "A fresh Kimi hard-blocker decision precedes Astra max. No paid fallback."
                )
            elif cfg["focused"]:
                print(
                    "Focused pair: 4 Kimi attempts, 12 other development calls, up to 11 manuscript and review calls."
                )
        else:
            from .erdos_brief import bibliography

            archive = collect(ROOT)
            archive["seed"] = {**archive["seed"], "literature": bibliography()}
            print(
                "Research memory:",
                digest(archive)[:12],
                sum(map(len, archive["notes"].values())),
                "prior excerpts,",
                len(archive["skipped"]),
                "skipped journals",
            )
        if b := cfg["funding"]:
            print(
                "Funded plan",
                json.dumps({k: round(v, 8) for k, v in b.items()}),
                "USD ceilings. Unfunded waves removed.",
            )
            if cfg.get("sol_supervision"):
                print(
                    (
                        "After a pair without a delivered consultation, subject to surplus, "
                        if a.expert_led
                        else "Every three completed councils, "
                    )
                    + "two Sol attacks and one advisory synthesis."
                    + f" {funding.supervision_batches(cfg, [])} batches fit alongside the full exchanges."
                )
        if cfg["opening_usd"]:
            print(f"First inference: GPT-6.3 Astra at max. USD {cfg['opening_usd']:.3f} reserved.")
        if not a.live:
            if cfg.get("ultramath_synthesis"):
                print(
                    "One private Ultramath synthesis plus one direct check. Platform usage separately metered."
                )
            if cfg["continuous"]:
                duration = "no campaign deadline" if a.until_stopped else f"{a.hours:g} hours"
                if a.request_seconds:
                    duration += f", {a.request_seconds}s per request"
                elif cfg["wait_for_completion"]:
                    duration += ", no local generation timeout"
                print(
                    f"Offline continuous plan: {duration}, {cfg['students']} rotation slots, "
                    f"{cfg['panels']} Kimi panels, {cfg['panels'] // 2} joint attempts per rotation, "
                    "up to three standard versions and six reviews per attempt, "
                    f"parallel ceiling {cfg['parallel']}, OpenAI cap USD {a.usd:g}, "
                    f"Professor waves {cfg['funding'].get('waves', 0)}"
                )
                if a.expert_led:
                    print(
                        "Up to 15 council calls. A funded exchange reuses the tested routes. "
                        "Sol follows a delivered Astra proposal when configured."
                    )
                elif cfg.get("expert_protocol"):
                    print(
                        "One definition repair with two fresh reviews can use three spare seats within the 27-call limit."
                    )
                return
            print(
                "Offline plan:",
                cfg["rounds"],
                "councils,",
                cfg["hours"],
                "hours,",
                int(bool(cfg["gap"])),
                "exchange, OpenAI cap USD",
                a.usd,
            )
            return
        path = ROOT / uuid.uuid4().hex[:16]
        path.mkdir(parents=True)
        save(path / "research-memory.json", archive)
        persist(
            path,
            {
                "config": cfg,
                **({"evidence_protocol": 1} if cfg["continuous"] else {}),
                **({"bibliography": archive} if cfg["informed"] else {"archive": archive}),
                "deadline": None if a.until_stopped else time.time() + 3600 * a.hours,
                "status": "running",
                "runs": [],
                "memory": {},
                "seen": [],
            },
        )
    print("Campaign", path.name, flush=True)
    with closing(sqlite3.connect(path / "lock.db", timeout=0)) as lock:
        try:
            lock.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise ProblemError("Campaign already active") from exc
        state = json.loads((path / "state.json").read_text(encoding="utf8"))
        if not a.live or state["status"] not in ("running", "paused"):
            print(state["status"], path / "report.md")
            return
        if state["config"]["flags"] and not a.allow_openai:
            raise ProblemError("Mixed resume requires --allow-openai. Original cap remains fixed.")
        cfg = state["config"]
        if a.no_request_timeout and not cfg.get("continuous"):
            raise ProblemError("--no-request-timeout requires a continuous campaign")
        if a.no_request_timeout and not cfg.get("wait_for_completion"):
            # The original deadline, child manifests, reservations and receipts stay frozen.
            state["wait_for_completion_since"] = time.time()
            cfg["wait_for_completion"] = True
            persist(path, state)
        if state["status"] == "paused":
            state["status"] = "running"
            persist(path, state)
        try:
            if cfg.get("wait_for_completion"):
                client = Client(wait_for_completion=True)
            else:
                client = Client(timeout=None) if state["deadline"] is None else Client()
            async with client:
                await drive(path, state, client, await client.discover())
        except asyncio.CancelledError:
            if state["status"] == "running":
                state["status"] = "paused"
                if cfg.get("expert_protocol"):
                    from .director import dashboard
                    from .threads import snapshot

                    for row in state["runs"]:
                        if not row.get("done"):
                            with closing(Journal(row["id"], readonly=True)) as log:
                                log.verify()
                                row.update(snapshot(state, log))
                    save(path / "progress.json", dashboard(state))
                persist(path, state)
            raise
