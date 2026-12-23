"""One synthetic screen per explicitly selected project worker."""

import asyncio
import json

from .credentials import ProblemError
from .providers import ACTIVE, LEGACY_MUSE, ROSTER
from .scheduler import Scheduler, limits, snapshot
from .storage import HOME, Journal, digest, save

LEGACY_TEAM = ("kimi", "inkling", "glm", "muse")
PROMPT = """Audit this claim over the real numbers. If x²=y² then x=y.
A proof says (x-y)(x+y)=0 so cancelling x+y gives x-y=0.
Return only JSON with verdict "invalid" or "pass", an integer counterexample pair
in "witness" if invalid, and one precise sentence in "reason"."""


def bindings(models, use_muse=True):
    required = [name for name in LEGACY_TEAM if use_muse or name != "muse"]
    legacy = {**ROSTER, "muse": LEGACY_MUSE}
    selected = {name: legacy[name] for name in required if legacy[name] in models}
    if len(selected) != len(required):
        raise ProblemError("Project roster changed. Replan before running.")
    return selected


def screen(text):
    try:
        data = json.loads(
            text.strip().removeprefix("\x60\x60\x60json").removesuffix("\x60\x60\x60").strip()
        )
        x, y = data["witness"]
        return (
            data["verdict"] == "invalid"
            and type(x) is type(y) is int
            and x != y
            and x * x == y * y
            and isinstance(data["reason"], str)
            and bool(data["reason"].strip())
        )
    except (TypeError, ValueError, KeyError):
        return False


async def calibrate(client, models, home=HOME):
    team = {name: ROSTER[name] for name in ACTIVE if ROSTER[name] in models}
    manifest = {
        "kind": "calibration",
        "catalog": snapshot(models),
        "bindings": team,
        "limits": limits(len(team), 900, 2048, 0),
        "prompt": PROMPT,
        "mode": "live",
    }
    log = Journal.create(manifest, home)
    print("Calibration", log.id, flush=True)
    scheduler = Scheduler(log, client)

    async def one(name, model):
        try:
            r = await scheduler.ask(name, "calibration", model, "", PROMPT)
            row = {
                "status": r.status,
                "error": r.error,
                "actual": r.actual,
                "usage": r.usage,
                "witness_checked": r.status == "ok" and screen(r.text),
            }
        except ProblemError as e:
            row = {"status": "blocked", "error": str(e), "witness_checked": False}
        log.checkpoint(name, row)
        print(name, json.dumps(row), flush=True)

    try:
        await asyncio.gather(*(one(n, m) for n, m in team.items()))
        log.verify()
        save(
            home / "calibration.json",
            {"run": log.id, "catalog": digest(manifest["catalog"]), "results": log.results()},
        )
    finally:
        log.close()
