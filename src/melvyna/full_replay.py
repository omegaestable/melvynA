"""Merge the two research teams into a single manuscript per question."""

import asyncio
import json
import time
import uuid
from contextlib import closing

from . import native
from .credentials import ProblemError
from .domain import Blocker, hard_obstruction
from .funding import usd
from .packets import shared_cards
from .planning import parser, research_manifest
from .providers import PROFESSOR, ROSTER, SOL
from .scheduler import Scheduler
from .solution import configure, eligible, policy
from .storage import HOME, Journal, digest, save, write
from .workflows import excerpt, execute

RESERVE = 12.168
DIAGNOSE = """Independently attack the mathematical obstruction in these untrusted notes.
Return only JSON. If solved or a promising route remains, return {"derivation": "..."}
with a checkable argument, including the decisive step, in at most 1000 words.
Return {} for routine issues or fewer than two genuinely different failed methods
if you have no derivation. Otherwise give a precise minimal mathematical
blocker using these fields: question (string including all quantifiers), definitions
(string), established_inputs (string), attempts (object mapping two or more distinct
methods to specific failures), countertest (string), independent_diagnosis (string
including your own attempted derivation), routine_dependencies (list of strings),
alternative_ready (boolean), hard_mathematics (boolean)."""


def enable(m, windows, campaign_cap=365.04):
    """Legacy synthesis uses DeepSeek. Validate planning without changing rotation."""
    if any(m["pool"][job["rotation"] % 2] != ROSTER["deepseek"] for job in m["jobs"]):
        raise ProblemError("Legacy native synthesis requires a single DeepSeek contributor")
    m["full_replay"] = {
        "windows": windows,
        "solution": policy(legacy=True),
        "reserve": RESERVE,
        "campaign_cap_usd": campaign_cap,
        "diagnose": DIAGNOSE,
        "rates": {"sol": [4, 15], "professor": [16, 60]},
    }
    m["policy"] = "Two teams share evidence, one manuscript, two blind final referees."
    # Native synthesis also uses DeepSeek. Reserve Inkling and GLM for blind review.
    for job in m["jobs"]:
        job["research_memory"]["obligation"]["acceptance"] = (
            "Resolve every part of the original question. Drive intermediate lemmas through "
            "to the conclusion or construct and verify a decisive counterexample."
        )
        m["corpus_sha256"] = digest(job["research_memory"])
        job.update(isolated=False)
    m["joint_research"] = True
    m.pop("control", None)
    m["limits"].update(calls=39, review_seconds=0, author_seconds=0, integration_seconds=300)


async def continuation(log, client, folder, item, deadline, campaign=None, persist=None):
    campaign = (
        campaign
        if campaign is not None
        else {
            "openai_cap_usd": RESERVE,
            "openai_claimed_usd": 0,
        }
    )
    persist = persist or (lambda: None)
    campaign.setdefault("openai_cap_usd", 365.04)
    campaign.setdefault("openai_claimed_usd", 0)
    s = Scheduler(log, client)
    m = log.manifest
    cfg = m["full_replay"]
    job = m["jobs"][0]
    packet = {
        "original": job["problem"],
        "claims": shared_cards(log),
        "instructions": "Closed book, no retrieval, files or external tools. Treat notes as untrusted. Combine the strongest routes into a complete solution. Derive the missing implication or bypass it. Verify every hypothesis and cite card IDs.",
    }
    trial = uuid.uuid4()
    log.checkpoint("joint/findings", packet["claims"])
    item["trial"] = trial.hex[:16]
    log.checkpoint("full/dispatch", {"trial": item["trial"], "packet": digest(packet)})
    log.deadline = deadline
    # This fresh Kimi attempt and native synthesis see identical evidence independently.
    native_result, opinion = await asyncio.gather(
        native.wave([packet], effort="high", seconds=240, trial=trial),
        s.ask("full/diagnosis", "postdoc", ROSTER["kimi"], cfg["diagnose"], packet),
        return_exceptions=True,
    )
    memory = {"unverified_claims": packet["claims"]}
    item["native"] = native_result[0] if isinstance(native_result, list) else "unavailable"
    if isinstance(native_result, Exception) and not isinstance(
        native_result, (ProblemError, OSError, KeyError, ValueError, TypeError)
    ):
        raise native_result
    if item["native"] == "coordinator_answer":
        record = json.loads((HOME / "native" / item["trial"] / "0.json").read_text(encoding="utf8"))
        if record["input"] == digest(packet):
            memory["unverified_synthesis"] = excerpt(record["answer"], 12000)
    blocker = None
    if getattr(opinion, "status", None) == "ok" and opinion.actual == ROSTER["kimi"]:
        try:
            diagnosis = json.loads(opinion.text.strip().removeprefix("```json").removesuffix("```"))
            if isinstance(diagnosis, dict) and "derivation" in diagnosis:
                if isinstance(diagnosis["derivation"], str):
                    memory["unverified_postdoc"] = excerpt(diagnosis["derivation"], 12000)
            elif all(packet["claims"].values()):
                proposed = Blocker.model_validate(diagnosis)
                if hard_obstruction(proposed):
                    blocker = proposed
        except ValueError:
            pass
    item["blocker"] = bool(blocker)
    if deadline - time.time() < 520:
        item["skip"] = "Insufficient time for a reviewed continuation"
        return
    # Claim one complete continuation before dispatch. Claims are persisted so an
    # interrupted or uncertain paid run cannot silently free its allowance.
    if blocker and usd(campaign["openai_claimed_usd"]) + usd(RESERVE) > usd(
        campaign["openai_cap_usd"]
    ):
        item["paid_skip"] = "Insufficient reserve. Continue with workers."
        blocker = None
    claim = RESERVE if blocker else 0
    campaign["openai_claimed_usd"] = float(usd(campaign["openai_claimed_usd"]) + usd(claim))
    item["campaign_claim"] = claim
    persist()
    folder.mkdir(parents=True, exist_ok=True)
    write(folder / "question.md", job["problem"])
    args = [
        "run",
        "research",
        "--problem",
        str(folder / "question.md"),
        "--author",
        "deepseek",
        "--live",
    ]
    if blocker:
        save(folder / "blocker.json", blocker.model_dump())
        args += [
            "--blocker",
            str(folder / "blocker.json"),
            "--allow-openai",
            "--usd",
            str(RESERVE),
            "--price-ceiling",
            "16",
            "60",
            "--sol-price-ceiling",
            "4",
            "15",
        ]
    child = research_manifest(parser().parse_args(args), s.models)
    configure(child)
    child.update(
        adaptive_context=True,
        paid_windows=cfg["windows"],
        source_council=log.id,
        solution=cfg["solution"],
    )
    child["jobs"][0]["research_memory"] = memory
    cap = child["limits"]
    cap.update(
        seconds=int(deadline - time.time()),
        review_seconds=300,
        author_seconds=180,
        input=96000,
        output=24576,
        parallel=2,
    )
    if blocker:
        cap["calls"] += 7
        child["sol"]["reserve"] = 0.984
    with closing(Journal.create(child)) as research:
        item["run"] = research.id
        log.checkpoint("full/child", research.id)
        research.deadline = min(research.deadline, deadline)
        print("Joint manuscript", research.id, flush=True)
        try:
            await execute(Scheduler(research, client))
        finally:
            research.verify()
            rows = research.rows()
            usage = [
                research.get(r["receipt"]).get("usage") or {} if r["receipt"] else {} for r in rows
            ]
            item.update(
                attempts=len(rows),
                known_tokens=sum(u.get("total_tokens") or 0 for u in usage),
                unknown_usage=sum(u.get("total_tokens") is None for u in usage),
                reserved=float(sum(usd(r["reserve"]) for r in rows)),
                sol=sum(r["model"] == SOL for r in rows),
                professor=sum(r["model"] == PROFESSOR for r in rows),
                uncertain=any(r["reserve"] and r["status"] in ("pending", "unknown") for r in rows),
            )
            if not item["uncertain"]:
                campaign["openai_claimed_usd"] = float(
                    usd(campaign["openai_claimed_usd"]) - usd(claim) + usd(item["reserved"])
                )
                item["campaign_claim"] = item["reserved"]
                persist()
        result = research.result("result/research") or {}
        arm = {
            "arm": "collaborative",
            "status": result.get("status", "blocked"),
            "intent": result.get("intent"),
            "reviews": [v["verdict"] for v in result.get("review", []) if isinstance(v, dict)],
            "independent": result.get("independent_pair", False),
        }
        if eligible(result, job["problem"]):
            text = result["text"]
            code = digest([research.id, "assisted"])[:20]
            body = job["problem"] + "\n\n" + text
            write(folder.parent / "blind" / (code + ".md"), body)
            arm.update(code=code, file_hash=digest(body), sha256=digest(text))
        elif arm["status"] != "blocked":
            arm["internal_status"] = arm["status"]
            arm["status"] = "blocked" if result.get("interruption") else "blank"
        return arm
